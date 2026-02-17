"""
OpenAI API integration for the team matching system.
Uses the provided OpenAI API key for LLM-based proposal analysis and expertise extraction.
"""

import os
import json
from typing import List, Dict, Optional
from team_matcher import ProposalCall, FacultyMember


class OpenAIProposalAnalyzer:
    """
    OpenAI-based proposal analyzer for extracting information from proposal calls.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize OpenAI analyzer.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            model: Model to use (gpt-4o-mini is cheaper, gpt-4 is more accurate)
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("Install openai package: pip install openai")
        
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY env var or pass api_key parameter.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def extract_themes(self, synopsis: str) -> List[str]:
        """Extract key research themes using OpenAI"""
        prompt = f"""Extract the main research themes and focus areas from this NSF proposal call synopsis.

Return ONLY a JSON array of theme names, nothing else. Be specific and concise.

Synopsis:
{synopsis}

Example output format: ["fire science", "data analytics", "education", "machine learning"]

Return the JSON array:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing research proposals. Return only valid JSON arrays, no other text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"} if "gpt-4o" in self.model else None
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON
            try:
                # Try direct JSON parse
                data = json.loads(content)
                if isinstance(data, dict):
                    # If it's a dict, look for themes key
                    themes = data.get('themes', data.get('theme', []))
                    if isinstance(themes, list):
                        return themes
                elif isinstance(data, list):
                    return data
            except:
                # Try to extract from text
                content = content.replace('```json', '').replace('```', '').strip()
                data = json.loads(content)
                if isinstance(data, dict):
                    return data.get('themes', data.get('theme', []))
                return data if isinstance(data, list) else []
            
            return []
            
        except Exception as e:
            print(f"Error extracting themes: {e}")
            return []
    
    def extract_required_expertise(self, synopsis: str) -> List[str]:
        """Extract required expertise areas using OpenAI"""
        prompt = f"""What specific expertise areas are required or preferred for this proposal?

Return ONLY a JSON array of expertise area names, nothing else. Be specific.

Synopsis:
{synopsis}

Example output format: ["fire behavior modeling", "experimental methods", "data science", "machine learning"]

Return the JSON array:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing research proposals. Return only valid JSON arrays, no other text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            content = content.replace('```json', '').replace('```', '').strip()
            
            try:
                data = json.loads(content)
                if isinstance(data, dict):
                    return data.get('expertise', data.get('expertise_areas', []))
                return data if isinstance(data, list) else []
            except:
                return []
            
        except Exception as e:
            print(f"Error extracting expertise: {e}")
            return []
    
    def analyze_proposal_call(self, title: str, synopsis: str) -> ProposalCall:
        """Analyze a proposal call and extract all information"""
        from team_matcher import ProposalCall
        
        print("Analyzing proposal with OpenAI...")
        
        themes = self.extract_themes(synopsis)
        expertise = self.extract_required_expertise(synopsis)
        
        # Extract keywords (simple approach, or use LLM)
        keywords = self._extract_keywords(synopsis)
        
        # Estimate team size
        team_size = self._estimate_team_size(synopsis)
        
        print(f"  ✓ Extracted {len(themes)} themes")
        print(f"  ✓ Extracted {len(expertise)} expertise areas")
        
        return ProposalCall(
            title=title,
            synopsis=synopsis,
            key_themes=themes,
            required_expertise=expertise,
            keywords=keywords,
            focus_areas=themes,
            team_size_range=team_size
        )
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        import re
        from collections import Counter
        
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        stop_words = {'this', 'that', 'with', 'from', 'will', 'have', 'been', 'their', 'there', 'program', 'proposal'}
        keywords = [w for w in words if w not in stop_words]
        return [word for word, _ in Counter(keywords).most_common(20)]
    
    def _estimate_team_size(self, synopsis: str) -> tuple:
        """Estimate appropriate team size"""
        min_size, max_size = 3, 6
        
        synopsis_lower = synopsis.lower()
        if 'multidisciplinary' in synopsis_lower or 'interdisciplinary' in synopsis_lower:
            min_size, max_size = 4, 8
        if 'collaborative' in synopsis_lower:
            min_size = max(min_size, 3)
        
        return (min_size, max_size)


class OpenAIFacultyExtractor:
    """
    OpenAI-based faculty expertise extractor.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize OpenAI extractor.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            model: Model to use
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("Install openai package: pip install openai")
        
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY env var or pass api_key parameter.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def extract_expertise_from_profile(self, name: str, research_interests: str, 
                                       publications: List[str]) -> Dict:
        """
        Extract structured expertise using OpenAI.
        
        Args:
            name: Faculty name
            research_interests: Research interests text
            publications: List of publication titles
        
        Returns:
            Dict with expertise_areas and keywords
        """
        profile_text = f"""
Name: {name}
Research Interests: {research_interests}
Publications: {', '.join(publications[:10])}
"""
        
        prompt = f"""Extract structured expertise information from this faculty profile.

Return a JSON object with:
- expertise_areas: array of expertise categories (e.g., ["fire science", "data science", "modeling"])
- keywords: array of important research keywords (max 15)

Profile:
{profile_text}

Return ONLY the JSON object, nothing else:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing research profiles. Return only valid JSON, no other text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            try:
                result = json.loads(result_text)
                return {
                    'expertise_areas': result.get('expertise_areas', []),
                    'keywords': result.get('keywords', [])[:15]
                }
            except json.JSONDecodeError:
                return {'expertise_areas': [], 'keywords': []}
                
        except Exception as e:
            print(f"Error extracting expertise for {name}: {e}")
            return {'expertise_areas': [], 'keywords': []}


def create_openai_system(faculty: List[FacultyMember], api_key: Optional[str] = None):
    """
    Create a TeamMatchingSystem with OpenAI integration.
    
    Args:
        faculty: List of FacultyMember objects
        api_key: OpenAI API key (optional, uses env var if not provided)
    
    Returns:
        TeamMatchingSystem with OpenAI analyzers
    """
    from team_matcher import TeamMatchingSystem
    
    analyzer = OpenAIProposalAnalyzer(api_key=api_key)
    extractor = OpenAIFacultyExtractor(api_key=api_key)
    
    # Get API key for LLM rationale generation
    llm_api_key = api_key or os.getenv('OPENAI_API_KEY')
    
    # Create system with OpenAI components and LLM client
    system = TeamMatchingSystem(faculty, llm_client=llm_api_key)
    
    # Replace analyzers with OpenAI versions
    system.analyzer = analyzer
    system.extractor = extractor
    
    return system


if __name__ == "__main__":
    import os
    
    # Check API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("⚠️  OPENAI_API_KEY not set")
        print("Set it with: export OPENAI_API_KEY='your-key'")
    else:
        print("✓ OpenAI API key found")
        print(f"  Key: {api_key[:20]}...")
    
    print("\nUsage:")
    print("  from openai_integration import create_openai_system")
    print("  system = create_openai_system(faculty, api_key=api_key)")
    print("  results = system.process_proposal_call(title, synopsis)")

