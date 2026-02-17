"""
Tool to help collect and populate faculty data for the 26 UA faculty members.
Can be used to manually input data or scrape from web pages.
"""

import json
import csv
from typing import List, Dict, Optional
from team_matcher import FacultyMember, FacultyExpertiseExtractor


def load_ua_faculty() -> List[Dict]:
    """Load the 26 UA faculty members from JSON"""
    with open('ua_faculty_data.json', 'r') as f:
        return json.load(f)


def save_ua_faculty(faculty_data: List[Dict]):
    """Save faculty data back to JSON"""
    with open('ua_faculty_data.json', 'w') as f:
        json.dump(faculty_data, f, indent=2)


def update_faculty_member(name: str, updates: Dict):
    """Update a specific faculty member's data"""
    faculty_data = load_ua_faculty()
    
    for faculty in faculty_data:
        if faculty['name'] == name:
            faculty.update(updates)
            save_ua_faculty(faculty_data)
            print(f"Updated {name}")
            return True
    
    print(f"Faculty member {name} not found")
    return False


def add_faculty_expertise_from_text(name: str, research_text: str, 
                                    extractor: Optional[FacultyExpertiseExtractor] = None):
    """
    Add expertise information for a faculty member from research text.
    Uses LLM-based extraction if extractor is provided.
    """
    if extractor is None:
        extractor = FacultyExpertiseExtractor()
    
    # Extract expertise
    expertise_data = extractor.extract_expertise_from_profile(
        name, research_text, []
    )
    
    # Update faculty member
    updates = {
        'research_interests': research_text,
        'expertise_areas': expertise_data['expertise_areas'],
        'keywords': expertise_data['keywords']
    }
    
    return update_faculty_member(name, updates)


def scrape_faculty_from_ua_website(name: str, url: str) -> Dict:
    """
    Scrape faculty information from UA website.
    In production, this would use BeautifulSoup or Selenium.
    """
    try:
        import requests
        from bs4 import BeautifulSoup
        
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract information (adjust selectors based on UA website structure)
        data = {
            'name': name,
            'department': '',
            'research_interests': '',
            'publications': []
        }
        
        # Try to find department
        dept_elem = soup.find('div', class_='department') or \
                   soup.find('span', class_='dept') or \
                   soup.find(text=lambda t: 'Department' in str(t))
        if dept_elem:
            data['department'] = dept_elem.get_text().strip()
        
        # Try to find research interests
        research_elem = soup.find('div', class_='research') or \
                       soup.find('section', id='research') or \
                       soup.find('h2', text='Research Interests')
        if research_elem:
            data['research_interests'] = research_elem.get_text().strip()
        
        # Try to find publications
        pub_elems = soup.find_all('div', class_='publication') or \
                   soup.find_all('li', class_='pub')
        data['publications'] = [pub.get_text().strip() for pub in pub_elems[:10]]
        
        return data
        
    except ImportError:
        print("Install required packages: pip install beautifulsoup4 requests")
        return {}
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return {}


def interactive_data_entry():
    """
    Interactive tool to manually enter faculty data.
    """
    faculty_data = load_ua_faculty()
    
    print("=" * 80)
    print("UA Faculty Data Entry Tool")
    print("=" * 80)
    print(f"\nTotal faculty members: {len(faculty_data)}")
    print("\nFaculty list:")
    for i, faculty in enumerate(faculty_data, 1):
        status = "✓" if faculty.get('research_interests') else "○"
        print(f"{i:2d}. {status} {faculty['name']}")
    
    print("\nOptions:")
    print("1. Update a faculty member")
    print("2. Bulk import from CSV")
    print("3. Export to CSV template")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        name = input("Enter faculty name (exact match): ").strip()
        faculty = next((f for f in faculty_data if f['name'] == name), None)
        
        if not faculty:
            print(f"Faculty {name} not found")
            return
        
        print(f"\nUpdating {name}")
        print("(Press Enter to skip a field)")
        
        dept = input(f"Department [{faculty.get('department', '')}]: ").strip()
        if dept:
            faculty['department'] = dept
        
        research = input(f"Research Interests [{faculty.get('research_interests', '')}]: ").strip()
        if research:
            faculty['research_interests'] = research
        
        print("Enter expertise areas (comma-separated, or press Enter to auto-extract):")
        expertise_input = input().strip()
        if expertise_input:
            faculty['expertise_areas'] = [e.strip() for e in expertise_input.split(',')]
        elif research:
            # Auto-extract if research interests provided
            extractor = FacultyExpertiseExtractor()
            expertise_data = extractor.extract_expertise_from_profile(
                name, research, faculty.get('publications', [])
            )
            faculty['expertise_areas'] = expertise_data['expertise_areas']
            faculty['keywords'] = expertise_data['keywords']
        
        print("Enter publications (one per line, empty line to finish):")
        publications = []
        while True:
            pub = input().strip()
            if not pub:
                break
            publications.append(pub)
        if publications:
            faculty['publications'] = publications
        
        print("Enter collaborators (comma-separated):")
        collab_input = input().strip()
        if collab_input:
            faculty['collaboration_history'] = [c.strip() for c in collab_input.split(',')]
        
        save_ua_faculty(faculty_data)
        print(f"\n✓ Updated {name}")
    
    elif choice == '2':
        csv_file = input("Enter CSV filename: ").strip()
        import_from_csv(csv_file)
    
    elif choice == '3':
        export_csv_template('ua_faculty_template.csv')
        print("Template exported to ua_faculty_template.csv")
    
    elif choice == '4':
        print("Exiting...")


def export_csv_template(filename: str = 'ua_faculty_template.csv'):
    """Export a CSV template for bulk data entry"""
    faculty_data = load_ua_faculty()
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'name', 'department', 'research_interests', 
            'expertise_areas', 'keywords', 'publications', 'collaborators'
        ])
        
        for faculty in faculty_data:
            writer.writerow([
                faculty['name'],
                faculty.get('department', ''),
                faculty.get('research_interests', ''),
                ';'.join(faculty.get('expertise_areas', [])),
                ';'.join(faculty.get('keywords', [])),
                ';'.join(faculty.get('publications', [])),
                ';'.join(faculty.get('collaboration_history', []))
            ])


def import_from_csv(filename: str):
    """Import faculty data from CSV"""
    faculty_data = load_ua_faculty()
    faculty_dict = {f['name']: f for f in faculty_data}
    
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            name = row['name']
            if name in faculty_dict:
                faculty = faculty_dict[name]
                faculty['department'] = row.get('department', faculty.get('department', ''))
                faculty['research_interests'] = row.get('research_interests', faculty.get('research_interests', ''))
                
                if row.get('expertise_areas'):
                    faculty['expertise_areas'] = [e.strip() for e in row['expertise_areas'].split(';') if e.strip()]
                
                if row.get('keywords'):
                    faculty['keywords'] = [k.strip() for k in row['keywords'].split(';') if k.strip()]
                
                if row.get('publications'):
                    faculty['publications'] = [p.strip() for p in row['publications'].split(';') if p.strip()]
                
                if row.get('collaborators'):
                    faculty['collaboration_history'] = [c.strip() for c in row['collaborators'].split(';') if c.strip()]
    
    save_ua_faculty(faculty_data)
    print(f"Imported data from {filename}")


def convert_to_faculty_objects() -> List[FacultyMember]:
    """Convert JSON data to FacultyMember objects for use in the system"""
    faculty_data = load_ua_faculty()
    
    faculty_objects = []
    for data in faculty_data:
        # Only include faculty with some data
        if data.get('research_interests') or data.get('expertise_areas'):
            faculty_objects.append(FacultyMember(
                name=data['name'],
                department=data.get('department', ''),
                expertise_areas=data.get('expertise_areas', []),
                keywords=data.get('keywords', []),
                publications=data.get('publications', []),
                research_interests=data.get('research_interests', ''),
                collaboration_history=data.get('collaboration_history', [])
            ))
    
    return faculty_objects


def print_faculty_summary():
    """Print a summary of current faculty data"""
    faculty_data = load_ua_faculty()
    
    print("=" * 80)
    print("UA Faculty Data Summary")
    print("=" * 80)
    print(f"\nTotal faculty: {len(faculty_data)}")
    
    with_data = sum(1 for f in faculty_data if f.get('research_interests') or f.get('expertise_areas'))
    print(f"With data: {with_data}")
    print(f"Missing data: {len(faculty_data) - with_data}")
    
    print("\nFaculty with complete profiles:")
    for faculty in faculty_data:
        if faculty.get('research_interests') and faculty.get('expertise_areas'):
            print(f"  ✓ {faculty['name']} ({faculty.get('department', 'N/A')})")
            print(f"    Expertise: {', '.join(faculty.get('expertise_areas', [])[:3])}...")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'summary':
            print_faculty_summary()
        elif sys.argv[1] == 'export':
            export_csv_template()
            print("Template exported to ua_faculty_template.csv")
        elif sys.argv[1] == 'interactive':
            interactive_data_entry()
    else:
        print("UA Faculty Data Collector")
        print("\nUsage:")
        print("  python faculty_data_collector.py summary      - Show data summary")
        print("  python faculty_data_collector.py export      - Export CSV template")
        print("  python faculty_data_collector.py interactive - Interactive data entry")
        print("\nOr import in Python:")
        print("  from faculty_data_collector import convert_to_faculty_objects")
        print("  faculty = convert_to_faculty_objects()")

