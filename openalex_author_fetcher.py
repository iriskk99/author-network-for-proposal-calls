"""
Fetch author information from OpenAlex API.
OpenAlex provides free access to scholarly data including authors, publications, and citations.
"""

import requests
import os
import json
import time
from typing import List, Dict, Optional, Tuple
from team_matcher import FacultyMember

# OpenAlex API endpoints
OPENALEX_AUTHORS_URL = "https://api.openalex.org/authors"
OPENALEX_WORKS_URL = "https://api.openalex.org/works"
OPENALEX_PUBLISHERS_URL = "https://api.openalex.org/publishers"


def _request_json(url: str, params: Optional[Dict] = None, timeout: int = 30) -> Dict:
    """Helper for GET requests to OpenAlex API."""
    resp = requests.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def fetch_publisher(publisher_id: str, mailto: Optional[str] = None) -> Optional[Dict]:
    """Fetch a Publisher entity by OpenAlex ID (full URL or short ID).

    `publisher_id` is typically the Work.primary_location.source.host_organization.
    """
    if not publisher_id:
        return None
    # Accept either a full OpenAlex URL (https://openalex.org/P...) or a bare ID (P...)
    url = publisher_id
    if publisher_id.startswith("P"):
        url = f"{OPENALEX_PUBLISHERS_URL}/{publisher_id}"

    params = {}
    if mailto:
        params["mailto"] = mailto
    try:
        return _request_json(url, params=params)
    except Exception:
        return None


def find_author_by_name(
    author_name: str,
    institution_hint: Optional[str] = None,
    mailto: Optional[str] = None,
    max_results: int = 25,
) -> Optional[Dict]:
    """
    Search OpenAlex authors by name and optionally institution hint.
    Returns the best-matching author dict, or None if not found.
    """
    params = {
        "search": author_name,
        "per-page": max_results,
    }
    if mailto:
        params["mailto"] = mailto

    try:
        data = _request_json(OPENALEX_AUTHORS_URL, params=params)
        results = data.get("results", [])

        if not results:
            return None

        # Prefer matches with institution hint in last_known_institution display_name
        if institution_hint:
            institution_hint_lower = institution_hint.lower()
            filtered = []
            for a in results:
                inst = a.get("last_known_institution") or {}
                inst_name = (inst.get("display_name") or "").lower()
                if institution_hint_lower in inst_name:
                    filtered.append(a)
            if filtered:
                return filtered[0]

        # Fallback: just take the first result
        return results[0]
    except Exception as e:
        print(f"Error finding author {author_name}: {e}")
        return None


def fetch_works_for_author(
    author_id: str,
    mailto: Optional[str] = None,
    per_page: int = 200,
    max_pages: Optional[int] = None,
) -> List[Dict]:
    """
    Fetch all works for an author using OpenAlex works endpoint.

    Uses filter: authorships.author.id:<author_id>
    """
    page = 1
    all_results: List[Dict] = []

    while True:
        # Keep the response light but include everything the dashboard needs.
        # (host_venue is deprecated; we use primary_location.)
        select = ",".join(
            [
                "id",
                "title",
                "publication_year",
                "publication_date",
                "type",
                "doi",
                "cited_by_count",
                "is_paratext",
                "is_retracted",
                "authorships",
                "primary_location",
                "topics",
                "primary_topic",
                "keywords",
                "funders",
                "awards",
            ]
        )
        params = {
            "filter": f"authorships.author.id:{author_id}",
            "per-page": per_page,
            "page": page,
            "sort": "publication_year:desc",  # Most recent first
            "select": select,
        }
        if mailto:
            params["mailto"] = mailto

        try:
            data = _request_json(OPENALEX_WORKS_URL, params=params)
            results = data.get("results", [])
            if not results:
                break

            all_results.extend(results)

            # pagination
            meta = data.get("meta", {})
            total_pages = meta.get("last_page")
            if total_pages is not None and page >= total_pages:
                break

            if max_pages is not None and page >= max_pages:
                break

            page += 1
        except Exception as e:
            print(f"Error fetching works page {page}: {e}")
            break

    return all_results


def save_raw_works_to_file(
    works: List[Dict],
    path: str,
) -> None:
    """Save raw OpenAlex works list to JSON."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(works, f, ensure_ascii=False, indent=2)


def load_raw_works_from_file(path: str) -> Optional[List[Dict]]:
    """Load raw works JSON if it exists, otherwise return None."""
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_author_and_works(
    author_name: str,
    institution_hint: Optional[str],
    data_dir: str = "data",
    mailto: Optional[str] = None,
    refresh: bool = False,
) -> Tuple[Optional[Dict], List[Dict]]:
    """
    Main helper:
      - Find author by name + institution hint
      - Fetch or load works
      - Persist raw JSON into data/author_works_raw.json
    """
    os.makedirs(data_dir, exist_ok=True)
    raw_path = os.path.join(data_dir, f"{author_name.replace(' ', '_').replace('/', '_')}_works_raw.json")

    # Find author
    author = find_author_by_name(
        author_name=author_name,
        institution_hint=institution_hint,
        mailto=mailto,
    )
    if not author:
        return None, []

    author_id = author["id"]

    # Raw works
    if not refresh:
        local_works = load_raw_works_from_file(raw_path)
        if local_works:
            return author, local_works

    works = fetch_works_for_author(
        author_id=author_id,
        mailto=mailto,
    )
    save_raw_works_to_file(works, raw_path)
    return author, works


class OpenAlexAuthorFetcher:
    """
    Fetch author data from OpenAlex API.
    Documentation: https://docs.openalex.org/
    """
    
    BASE_URL = "https://api.openalex.org"
    
    def __init__(self, rate_limit_delay: float = 0.1, mailto: Optional[str] = None, 
                 data_dir: str = "data", use_cache: bool = True):
        """
        Initialize OpenAlex fetcher.
        
        Args:
            rate_limit_delay: Delay between API calls (seconds) to respect rate limits
            mailto: Email for OpenAlex API (recommended for higher rate limits)
            data_dir: Directory to cache raw works data
            use_cache: Whether to use cached works data
        """
        self.rate_limit_delay = rate_limit_delay
        self.mailto = mailto
        self.data_dir = data_dir
        self.use_cache = use_cache
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'UA-Faculty-Team-Matcher/1.0 (mailto:your-email@ua.edu)'
        })
    
    def search_author(self, name: str, institution: str = "University of Alabama") -> Optional[Dict]:
        """
        Search for an author by name and institution.
        
        Args:
            name: Author name (e.g., "Xiaoming Guo")
            institution: Institution name
        
        Returns:
            Author data dict or None if not found
        """
        time.sleep(self.rate_limit_delay)
        return find_author_by_name(
            author_name=name,
            institution_hint=institution,
            mailto=self.mailto
        )
    
    def get_author_by_id(self, author_id: str) -> Optional[Dict]:
        """
        Get author by OpenAlex ID.
        
        Args:
            author_id: OpenAlex author ID (e.g., "A1234567890" or full URL)
        
        Returns:
            Author data dict or None
        """
        # Accept either full URL or short ID
        if author_id.startswith("https://"):
            url = author_id
        elif author_id.startswith("A"):
            url = f"{self.BASE_URL}/authors/{author_id}"
        else:
            url = f"{self.BASE_URL}/authors/{author_id}"
        
        try:
            time.sleep(self.rate_limit_delay)
            params = {}
            if self.mailto:
                params["mailto"] = self.mailto
            return _request_json(url, params=params)
        except Exception as e:
            print(f"Error fetching author {author_id}: {e}")
            return None
    
    def extract_expertise_from_openalex(self, author_data: Dict) -> Dict:
        """
        Extract expertise information from OpenAlex author data.
        
        Args:
            author_data: OpenAlex author data dict
        
        Returns:
            Dict with expertise_areas, keywords, publications, etc.
        """
        expertise_data = {
            'expertise_areas': [],
            'keywords': [],
            'publications': [],
            'research_interests': '',
            'collaboration_history': []
        }
        
        # Extract concepts (research areas)
        concepts = author_data.get('x_concepts', [])
        expertise_data['expertise_areas'] = [
            concept['display_name'].lower() 
            for concept in concepts[:10]  # Top 10 concepts
        ]
        
        # Extract keywords from concepts
        expertise_data['keywords'] = [
            concept['display_name'] 
            for concept in concepts[:15]
        ]
        
        # Extract research interests (summary of concepts)
        if concepts:
            expertise_data['research_interests'] = ', '.join([
                c['display_name'] for c in concepts[:5]
            ])
        
        # Get recent publications (will be fetched separately if needed)
        # Note: publications and collaborators are now fetched in fetch_faculty_member
        # to take advantage of caching
        
        return expertise_data
    
    def _get_author_publications(self, author_id: str, limit: int = 10) -> List[str]:
        """
        Get author's recent publications.
        
        Args:
            author_id: OpenAlex author ID
            limit: Maximum number of publications to fetch
        
        Returns:
            List of publication titles
        """
        try:
            # Extract short ID if full URL
            if "/" in author_id:
                author_id = author_id.split("/")[-1]
            
            works = fetch_works_for_author(
                author_id=author_id,
                mailto=self.mailto,
                per_page=limit,
                max_pages=1
            )
            
            publications = []
            for work in works[:limit]:
                title = work.get('title', '')
                if title:
                    publications.append(title)
            
            return publications
            
        except Exception as e:
            print(f"Error fetching publications: {e}")
            return []
    
    def _get_collaborators(self, author_id: str, limit: int = 20) -> List[str]:
        """
        Get author's frequent collaborators (co-authors).
        
        Args:
            author_id: OpenAlex author ID
            limit: Maximum number of works to analyze
        
        Returns:
            List of collaborator names
        """
        try:
            # Extract short ID if full URL
            if "/" in author_id:
                author_id = author_id.split("/")[-1]
            
            works = fetch_works_for_author(
                author_id=author_id,
                mailto=self.mailto,
                per_page=limit,
                max_pages=1
            )
            
            # Count co-authors
            collaborator_counts = {}
            author_name = None
            
            for work in works:
                authorships = work.get('authorships', [])
                for authorship in authorships:
                    author = authorship.get('author', {})
                    if author:
                        name = author.get('display_name', '')
                        auth_id = author.get('id', '')
                        # Extract short ID for comparison
                        if "/" in auth_id:
                            auth_id = auth_id.split("/")[-1]
                        
                        if auth_id != author_id:  # Not the main author
                            if name:
                                collaborator_counts[name] = collaborator_counts.get(name, 0) + 1
                        elif not author_name:
                            author_name = name  # Set the main author name
            
            # Return most frequent collaborators
            sorted_collabs = sorted(
                collaborator_counts.items(), 
                key=lambda x: x[1], 
                reverse=True
            )
            return [name for name, count in sorted_collabs[:10]]
            
        except Exception as e:
            print(f"Error fetching collaborators: {e}")
            return []
    
    def fetch_faculty_member(self, name: str, department: str = "", 
                            use_llm: bool = False, llm_analyzer=None,
                            refresh: bool = False) -> Optional[FacultyMember]:
        """
        Fetch complete faculty member data from OpenAlex.
        
        Args:
            name: Faculty member name
            department: Department name (optional)
            use_llm: Whether to use LLM for analysis
            llm_analyzer: LLM analyzer instance (if use_llm=True)
            refresh: Whether to refresh cached works data
        
        Returns:
            FacultyMember object or None
        """
        print(f"Fetching data for {name}...")
        
        # Search for author
        author_data = self.search_author(name, institution="University of Alabama")
        
        if not author_data:
            print(f"  ⚠️  Not found in OpenAlex")
            return None
        
        print(f"  ✓ Found: {author_data.get('display_name')}")
        
        # Get author ID
        author_id = author_data.get('id', '')
        if "/" in author_id:
            author_id = author_id.split("/")[-1]
        
        # Get works using new method (with caching)
        author, works_data = get_author_and_works(
            author_name=name,
            institution_hint="University of Alabama",
            data_dir=self.data_dir,
            mailto=self.mailto,
            refresh=refresh
        )
        
        if works_data:
            print(f"  ✓ Found {len(works_data)} publications")
        
        # Extract expertise (with or without LLM)
        if use_llm and llm_analyzer:
            print(f"  🤖 Using LLM analysis...")
            llm_result = llm_analyzer.analyze_author_from_openalex(author_data, works_data)
            expertise = {
                'expertise_areas': llm_result.get('expertise_areas', []),
                'keywords': llm_result.get('keywords', []),
                'research_interests': llm_result.get('research_interests', ''),
                'publications': [w.get('title', '') for w in (works_data or [])[:20]],
                'collaboration_history': self._get_collaborators(author_id, limit=20)
            }
            print(f"  ✓ LLM analysis complete")
        else:
            # Use basic extraction
            expertise = self.extract_expertise_from_openalex(author_data)
            # Get publications from works data
            if works_data:
                expertise['publications'] = [w.get('title', '') for w in works_data[:20] if w.get('title')]
            # Get collaborators
            expertise['collaboration_history'] = self._get_collaborators(author_id, limit=20)
        
        # Get department from OpenAlex if not provided
        if not department:
            institutions = author_data.get('last_known_institutions', [])
            if institutions:
                # Try to extract department from institution
                dept = institutions[0].get('display_name', '')
                if 'University of Alabama' in dept:
                    department = dept
            if not department:
                last_inst = author_data.get('last_known_institution', {})
                department = last_inst.get('display_name', '')
        
        # Create FacultyMember
        faculty = FacultyMember(
            name=name,
            department=department,
            expertise_areas=expertise['expertise_areas'],
            keywords=expertise['keywords'],
            publications=expertise.get('publications', []),
            research_interests=expertise.get('research_interests', '') or author_data.get('summary', ''),
            collaboration_history=expertise.get('collaboration_history', [])
        )
        
        print(f"  ✓ Extracted {len(expertise['expertise_areas'])} expertise areas")
        print(f"  ✓ Found {len(expertise.get('publications', []))} publications")
        print(f"  ✓ Found {len(expertise.get('collaboration_history', []))} collaborators")
        
        return faculty
    
    def batch_fetch_faculty(self, names: List[str], departments: Optional[List[str]] = None) -> List[FacultyMember]:
        """
        Fetch data for multiple faculty members.
        
        Args:
            names: List of faculty names
            departments: Optional list of departments (same order as names)
        
        Returns:
            List of FacultyMember objects
        """
        faculty_list = []
        departments = departments or [""] * len(names)
        
        print(f"Fetching data for {len(names)} faculty members from OpenAlex...")
        print("=" * 80)
        
        for i, name in enumerate(names):
            dept = departments[i] if i < len(departments) else ""
            faculty = self.fetch_faculty_member(name, dept)
            
            if faculty:
                faculty_list.append(faculty)
            
            print()  # Blank line between faculty
        
        print("=" * 80)
        print(f"Successfully fetched {len(faculty_list)}/{len(names)} faculty members")
        
        return faculty_list


def update_ua_faculty_from_openalex(mailto: Optional[str] = None, 
                                    use_cache: bool = True,
                                    refresh: bool = False):
    """
    Update UA faculty data from OpenAlex API.
    
    Args:
        mailto: Email for OpenAlex API (recommended for higher rate limits)
        use_cache: Whether to use cached works data
        refresh: Whether to refresh cached data
    """
    import json
    from faculty_data_collector import load_ua_faculty, save_ua_faculty
    
    # Load existing faculty data
    faculty_data = load_ua_faculty()
    fetcher = OpenAlexAuthorFetcher(
        mailto=mailto,
        data_dir="data",
        use_cache=use_cache
    )
    
    print("Updating UA faculty data from OpenAlex...")
    print("=" * 80)
    if mailto:
        print(f"Using mailto: {mailto}")
    print()
    
    updated_count = 0
    
    for faculty in faculty_data:
        name = faculty['name']
        
        # Skip if already has data and not refreshing
        if not refresh and faculty.get('research_interests') and faculty.get('expertise_areas'):
            print(f"⏭️  Skipping {name} (already has data)")
            continue
        
        print(f"\nProcessing {name}...")
        faculty_member = fetcher.fetch_faculty_member(
            name, 
            faculty.get('department', ''),
            refresh=refresh
        )
        
        if faculty_member:
            # Update faculty data
            faculty['department'] = faculty_member.department
            faculty['expertise_areas'] = faculty_member.expertise_areas
            faculty['keywords'] = faculty_member.keywords
            faculty['publications'] = faculty_member.publications
            faculty['research_interests'] = faculty_member.research_interests
            faculty['collaboration_history'] = faculty_member.collaboration_history
            
            updated_count += 1
            print(f"  ✓ Updated {name}")
        
        # Save periodically
        if updated_count % 5 == 0:
            save_ua_faculty(faculty_data)
            print(f"\n  💾 Saved progress ({updated_count} updated)")
    
    # Final save
    save_ua_faculty(faculty_data)
    print(f"\n{'='*80}")
    print(f"✓ Completed! Updated {updated_count} faculty members")
    print(f"  Data saved to ua_faculty_data.json")
    print(f"  Works data cached in data/ directory")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'update':
        # Update all UA faculty from OpenAlex
        update_ua_faculty_from_openalex()
    else:
        # Example: Fetch a single author
        fetcher = OpenAlexAuthorFetcher()
        
        print("OpenAlex Author Fetcher")
        print("=" * 80)
        print("\nExample usage:")
        print("  python openalex_author_fetcher.py update  # Update all UA faculty")
        print("\nOr in Python:")
        print("  from openalex_author_fetcher import OpenAlexAuthorFetcher")
        print("  fetcher = OpenAlexAuthorFetcher()")
        print("  faculty = fetcher.fetch_faculty_member('Xiaoming Guo')")

