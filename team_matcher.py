"""
Faculty Team Matching System for Funding Opportunities
Uses LLM and Network Science to match faculty teams to proposal calls
"""

import json
import re
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict
import networkx as nx
from itertools import combinations


@dataclass
class FacultyMember:
    """Represents a faculty member with their expertise and research profile"""
    name: str
    department: str
    expertise_areas: List[str]
    keywords: List[str]
    publications: List[str]  # Titles or abstracts
    research_interests: str
    collaboration_history: List[str]  # Names of previous collaborators
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ProposalCall:
    """Represents a call for proposals with extracted requirements"""
    title: str
    synopsis: str
    key_themes: List[str]
    required_expertise: List[str]
    keywords: List[str]
    focus_areas: List[str]
    team_size_range: Tuple[int, int]  # (min, max)
    
    def to_dict(self):
        return asdict(self)


@dataclass
class TeamRecommendation:
    """Represents a recommended team with rationale"""
    team_members: List[str]
    expertise_coverage: Dict[str, List[str]]  # theme -> members covering it
    complementarity_score: float
    collaboration_potential: float
    rationale: str
    confidence: float
    
    def to_dict(self):
        return asdict(self)


class LLMProposalAnalyzer:
    """
    Uses LLM to extract key information from proposal calls.
    In production, this would call OpenAI, Anthropic, or similar APIs.
    """
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client  # Would be OpenAI, Anthropic, etc.
    
    def extract_themes(self, synopsis: str) -> List[str]:
        """
        Extract key research themes from proposal synopsis.
        In production, this would use an LLM API call.
        """
        # Placeholder: In production, this would be an LLM prompt like:
        # "Extract the main research themes and focus areas from this NSF proposal call: {synopsis}"
        
        # Simple keyword-based extraction for demonstration
        themes = []
        synopsis_lower = synopsis.lower()
        
        # Common research themes
        theme_keywords = {
            'fire science': ['fire', 'wildfire', 'combustion', 'flame'],
            'data science': ['data', 'analytics', 'machine learning', 'ai'],
            'education': ['education', 'teaching', 'pedagogy', 'curriculum'],
            'sustainability': ['sustainability', 'environment', 'climate', 'green'],
            'safety': ['safety', 'risk', 'hazard', 'emergency'],
            'modeling': ['modeling', 'simulation', 'prediction', 'forecast'],
            'sensors': ['sensor', 'monitoring', 'detection', 'measurement'],
            'social science': ['social', 'behavior', 'community', 'human'],
            'engineering': ['engineering', 'design', 'system', 'infrastructure']
        }
        
        for theme, keywords in theme_keywords.items():
            if any(kw in synopsis_lower for kw in keywords):
                themes.append(theme)
        
        return themes
    
    def extract_required_expertise(self, synopsis: str) -> List[str]:
        """
        Extract required expertise areas from proposal call.
        In production, this would use an LLM API call.
        """
        # Placeholder: In production, this would be an LLM prompt like:
        # "What specific expertise areas are required or preferred for this proposal? {synopsis}"
        
        expertise_keywords = {
            'fire behavior modeling': ['fire behavior', 'fire modeling', 'combustion modeling'],
            'experimental fire science': ['experimental', 'laboratory', 'testing', 'measurement'],
            'data analytics': ['data analysis', 'statistics', 'analytics'],
            'education research': ['education', 'pedagogy', 'curriculum development'],
            'field research': ['field', 'wildfire', 'prescribed burn'],
            'computational methods': ['computational', 'simulation', 'numerical'],
            'sensor technology': ['sensor', 'instrumentation', 'monitoring'],
            'risk assessment': ['risk', 'hazard', 'assessment', 'evaluation'],
            'social science methods': ['social', 'survey', 'interview', 'qualitative']
        }
        
        required = []
        synopsis_lower = synopsis.lower()
        
        for expertise, keywords in expertise_keywords.items():
            if any(kw in synopsis_lower for kw in keywords):
                required.append(expertise)
        
        return required
    
    def analyze_proposal_call(self, title: str, synopsis: str) -> ProposalCall:
        """Main method to analyze a proposal call and extract all relevant information"""
        themes = self.extract_themes(synopsis)
        expertise = self.extract_required_expertise(synopsis)
        keywords = self._extract_keywords(synopsis)
        focus_areas = themes  # Could be refined further
        
        # Estimate team size from synopsis (default 3-6)
        team_size = self._estimate_team_size(synopsis)
        
        return ProposalCall(
            title=title,
            synopsis=synopsis,
            key_themes=themes,
            required_expertise=expertise,
            keywords=keywords,
            focus_areas=focus_areas,
            team_size_range=team_size
        )
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Simple extraction - in production, use LLM or NLP tools
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        # Filter common words
        stop_words = {'this', 'that', 'with', 'from', 'will', 'have', 'been', 'their', 'there'}
        keywords = [w for w in words if w not in stop_words]
        # Return top keywords
        from collections import Counter
        return [word for word, _ in Counter(keywords).most_common(20)]
    
    def _estimate_team_size(self, synopsis: str) -> Tuple[int, int]:
        """Estimate appropriate team size from proposal text"""
        # Default range
        min_size, max_size = 3, 6
        
        # Look for explicit mentions
        if 'multidisciplinary' in synopsis.lower() or 'interdisciplinary' in synopsis.lower():
            min_size, max_size = 4, 8
        
        if 'collaborative' in synopsis.lower():
            min_size = max(min_size, 3)
        
        return (min_size, max_size)


class FacultyExpertiseExtractor:
    """
    Extracts and structures faculty expertise from various sources.
    In production, this would scrape web pages, parse CVs, or use APIs.
    """
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
    
    def extract_expertise_from_profile(self, name: str, research_interests: str, 
                                       publications: List[str]) -> Dict:
        """
        Extract structured expertise from faculty profile.
        In production, this would use LLM to parse web pages or CVs.
        """
        # Combine all text sources
        all_text = f"{research_interests} {' '.join(publications)}"
        all_text_lower = all_text.lower()
        
        # Map to standard expertise categories
        expertise_areas = []
        expertise_map = {
            'fire science': ['fire', 'wildfire', 'combustion', 'flame', 'burn'],
            'data science': ['data', 'machine learning', 'ai', 'analytics', 'statistics'],
            'education': ['education', 'teaching', 'pedagogy', 'curriculum'],
            'modeling': ['modeling', 'simulation', 'prediction', 'computational'],
            'experimental': ['experimental', 'laboratory', 'testing', 'measurement'],
            'field research': ['field', 'wildfire', 'prescribed', 'outdoor'],
            'sensors': ['sensor', 'instrumentation', 'monitoring', 'detection'],
            'risk assessment': ['risk', 'hazard', 'assessment', 'safety'],
            'social science': ['social', 'behavior', 'community', 'human', 'survey']
        }
        
        for area, keywords in expertise_map.items():
            if any(kw in all_text_lower for kw in keywords):
                expertise_areas.append(area)
        
        # Extract keywords
        keywords = self._extract_keywords(all_text)
        
        return {
            'expertise_areas': expertise_areas,
            'keywords': keywords[:15]  # Top 15 keywords
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        stop_words = {'this', 'that', 'with', 'from', 'will', 'have', 'been', 'their'}
        keywords = [w for w in words if w not in stop_words]
        from collections import Counter
        return [word for word, _ in Counter(keywords).most_common(20)]


class TeamRecommender:
    """
    Uses network science and matching algorithms to recommend optimal teams.
    """
    
    def __init__(self, faculty_members: List[FacultyMember], llm_client=None):
        self.faculty_members = {f.name: f for f in faculty_members}
        self.collaboration_graph = self._build_collaboration_graph()
        self.expertise_graph = self._build_expertise_graph()
        self.llm_client = llm_client  # For LLM-generated rationale
    
    def _build_collaboration_graph(self) -> nx.Graph:
        """Build network graph based on collaboration history"""
        G = nx.Graph()
        
        # Add nodes
        for name in self.faculty_members.keys():
            G.add_node(name)
        
        # Add edges based on collaboration history
        for faculty in self.faculty_members.values():
            for collaborator in faculty.collaboration_history:
                if collaborator in self.faculty_members:
                    if G.has_edge(faculty.name, collaborator):
                        G[faculty.name][collaborator]['weight'] += 1
                    else:
                        G.add_edge(faculty.name, collaborator, weight=1)
        
        return G
    
    def _build_expertise_graph(self) -> nx.Graph:
        """Build network graph based on shared expertise"""
        G = nx.Graph()
        
        for name in self.faculty_members.keys():
            G.add_node(name)
        
        # Connect faculty with overlapping expertise
        for f1, f2 in combinations(self.faculty_members.keys(), 2):
            overlap = set(self.faculty_members[f1].expertise_areas) & \
                     set(self.faculty_members[f2].expertise_areas)
            if overlap:
                G.add_edge(f1, f2, weight=len(overlap), shared_expertise=list(overlap))
        
        return G
    
    def recommend_teams(self, proposal_call: ProposalCall, 
                       num_recommendations: int = 5) -> List[TeamRecommendation]:
        """
        Recommend teams that best match the proposal call requirements.
        """
        min_size, max_size = proposal_call.team_size_range
        
        # Score all faculty members for relevance
        faculty_scores = self._score_faculty_relevance(proposal_call)
        
        # Generate candidate teams
        candidate_teams = self._generate_candidate_teams(
            proposal_call, faculty_scores, min_size, max_size
        )
        
        # Score and rank teams
        scored_teams = []
        for team in candidate_teams:
            score_data = self._score_team(team, proposal_call)
            scored_teams.append((team, score_data))
        
        # Sort by overall score
        scored_teams.sort(key=lambda x: x[1]['overall_score'], reverse=True)
        
        # Generate recommendations
        recommendations = []
        for i, (team, score_data) in enumerate(scored_teams[:num_recommendations], 1):
            # Generate rationale (with LLM if available)
            rationale = self._generate_rationale(
                team, proposal_call, score_data['coverage'],
                score_data['complementarity'], score_data['collaboration']
            )
            
            rec = TeamRecommendation(
                team_members=team,
                expertise_coverage=score_data['coverage'],
                complementarity_score=score_data['complementarity'],
                collaboration_potential=score_data['collaboration'],
                rationale=rationale,
                confidence=score_data['overall_score']
            )
            recommendations.append(rec)
            if self.llm_client:
                print(f"  ✓ Generated LLM rationale for team {i}/{num_recommendations}")
        
        return recommendations
    
    def _score_faculty_relevance(self, proposal_call: ProposalCall) -> Dict[str, float]:
        """Score how relevant each faculty member is to the proposal"""
        scores = {}
        
        for name, faculty in self.faculty_members.items():
            score = 0.0
            
            # Match expertise areas
            expertise_match = len(set(faculty.expertise_areas) & 
                                 set(proposal_call.required_expertise))
            score += expertise_match * 2.0
            
            # Match themes
            theme_match = len(set(faculty.expertise_areas) & 
                              set(proposal_call.key_themes))
            score += theme_match * 1.5
            
            # Keyword overlap
            keyword_overlap = len(set(faculty.keywords) & 
                                 set(proposal_call.keywords))
            score += keyword_overlap * 0.3
            
            scores[name] = score
        
        return scores
    
    def _generate_candidate_teams(self, proposal_call: ProposalCall,
                                 faculty_scores: Dict[str, float],
                                 min_size: int, max_size: int) -> List[List[str]]:
        """Generate candidate teams using various strategies"""
        candidates = []
        
        # Strategy 1: Top-scoring individuals
        top_faculty = sorted(faculty_scores.items(), key=lambda x: x[1], reverse=True)
        top_names = [name for name, _ in top_faculty[:max_size]]
        
        # Generate teams of different sizes
        for size in range(min_size, min(max_size + 1, len(top_names) + 1)):
            candidates.append(top_names[:size])
        
        # Strategy 2: Ensure coverage of all required expertise
        expertise_to_faculty = defaultdict(list)
        for name, faculty in self.faculty_members.items():
            for exp in faculty.expertise_areas:
                if exp in proposal_call.required_expertise:
                    expertise_to_faculty[exp].append((name, faculty_scores[name]))
        
        # Build team covering all expertise
        coverage_team = set()
        for exp, faculty_list in expertise_to_faculty.items():
            if faculty_list:
                # Add top scorer for this expertise
                top_for_exp = max(faculty_list, key=lambda x: x[1])[0]
                coverage_team.add(top_for_exp)
        
        if len(coverage_team) >= min_size:
            candidates.append(list(coverage_team)[:max_size])
        
        # Strategy 3: Balanced teams with collaboration potential
        # Start with highest scorer, add complementary members
        if top_names:
            balanced_team = [top_names[0]]
            remaining = set(top_names[1:])
            
            while len(balanced_team) < max_size and remaining:
                best_addition = None
                best_score = -1
                
                for candidate in remaining:
                    # Score based on complementarity and collaboration
                    complementarity = self._calculate_complementarity(
                        balanced_team, candidate, proposal_call
                    )
                    collaboration = self._get_collaboration_score(balanced_team, candidate)
                    score = complementarity * 0.7 + collaboration * 0.3
                    
                    if score > best_score:
                        best_score = score
                        best_addition = candidate
                
                if best_addition:
                    balanced_team.append(best_addition)
                    remaining.remove(best_addition)
                else:
                    break
            
            if len(balanced_team) >= min_size:
                candidates.append(balanced_team)
        
        # Remove duplicates
        unique_candidates = []
        seen = set()
        for team in candidates:
            team_tuple = tuple(sorted(team))
            if team_tuple not in seen:
                seen.add(team_tuple)
                unique_candidates.append(team)
        
        return unique_candidates
    
    def _calculate_complementarity(self, existing_team: List[str], 
                                  candidate: str, proposal_call: ProposalCall) -> float:
        """Calculate how complementary a candidate is to existing team"""
        existing_expertise = set()
        for member in existing_team:
            existing_expertise.update(self.faculty_members[member].expertise_areas)
        
        candidate_expertise = set(self.faculty_members[candidate].expertise_areas)
        
        # New expertise not covered by team
        new_expertise = candidate_expertise - existing_expertise
        
        # How much of required expertise does new expertise cover?
        required = set(proposal_call.required_expertise)
        coverage = len(new_expertise & required)
        
        return coverage / max(len(required), 1)
    
    def _get_collaboration_score(self, existing_team: List[str], candidate: str) -> float:
        """Calculate collaboration potential score"""
        if not existing_team:
            return 0.5  # Neutral if no existing team
        
        total_score = 0.0
        for member in existing_team:
            if self.collaboration_graph.has_edge(member, candidate):
                total_score += self.collaboration_graph[member][candidate].get('weight', 1)
            else:
                # Check if they share expertise (indirect connection)
                if self.expertise_graph.has_edge(member, candidate):
                    total_score += 0.3
        
        return min(total_score / len(existing_team), 1.0)
    
    def _score_team(self, team: List[str], proposal_call: ProposalCall) -> Dict:
        """Score a team on multiple dimensions"""
        # Coverage: How well does team cover required expertise?
        team_expertise = set()
        for member in team:
            team_expertise.update(self.faculty_members[member].expertise_areas)
        
        coverage = {}
        for theme in proposal_call.key_themes:
            covering_members = [m for m in team 
                             if theme in self.faculty_members[m].expertise_areas]
            coverage[theme] = covering_members
        
        coverage_score = len(team_expertise & set(proposal_call.required_expertise)) / \
                        max(len(proposal_call.required_expertise), 1)
        
        # Complementarity: How well do members complement each other?
        complementarity = self._calculate_team_complementarity(team, proposal_call)
        
        # Collaboration potential
        collaboration = self._calculate_team_collaboration(team)
        
        # Overall score (weighted combination)
        overall = (coverage_score * 0.4 + complementarity * 0.3 + collaboration * 0.3)
        
        return {
            'coverage': coverage,
            'coverage_score': coverage_score,
            'complementarity': complementarity,
            'collaboration': collaboration,
            'overall_score': overall
        }
    
    def _calculate_team_complementarity(self, team: List[str], 
                                       proposal_call: ProposalCall) -> float:
        """Calculate how complementary team members are"""
        if len(team) < 2:
            return 0.5
        
        # Calculate pairwise complementarity
        total_complementarity = 0.0
        pairs = 0
        
        for m1, m2 in combinations(team, 2):
            exp1 = set(self.faculty_members[m1].expertise_areas)
            exp2 = set(self.faculty_members[m2].expertise_areas)
            
            # Complementarity: different but relevant expertise
            overlap = len(exp1 & exp2)
            union = len(exp1 | exp2)
            
            # Some overlap is good (can collaborate), but too much is redundant
            if union > 0:
                complementarity = 1 - (overlap / union)  # Higher = more complementary
                total_complementarity += complementarity
                pairs += 1
        
        return total_complementarity / max(pairs, 1)
    
    def _calculate_team_collaboration(self, team: List[str]) -> float:
        """Calculate team collaboration potential"""
        if len(team) < 2:
            return 0.5
        
        total_collab = 0.0
        pairs = 0
        
        for m1, m2 in combinations(team, 2):
            if self.collaboration_graph.has_edge(m1, m2):
                weight = self.collaboration_graph[m1][m2].get('weight', 1)
                total_collab += min(weight / 3.0, 1.0)  # Normalize
            elif self.expertise_graph.has_edge(m1, m2):
                total_collab += 0.3  # Shared expertise but no direct collaboration
            else:
                total_collab += 0.1  # No prior connection
            
            pairs += 1
        
        return total_collab / max(pairs, 1)
    
    def _generate_rationale(self, team: List[str], proposal_call: ProposalCall,
                           coverage: Dict, complementarity: float, 
                           collaboration: float) -> str:
        """Generate human-readable rationale for team recommendation"""
        
        # Try LLM generation if available
        if self.llm_client:
            try:
                rationale = self._generate_rationale_with_llm(
                    team, proposal_call, coverage, complementarity, collaboration
                )
                if rationale and len(rationale) > 50:  # Ensure we got a real response
                    return rationale
                else:
                    print(f"  ⚠️  LLM returned short/empty rationale, using template")
            except Exception as e:
                print(f"  ⚠️  LLM rationale generation failed: {e}, using template")
        
        # Fallback to template-based generation
        rationale_parts = []
        
        rationale_parts.append(f"This team of {len(team)} members provides strong coverage of the proposal requirements.")
        
        # Coverage details
        covered_themes = [theme for theme, members in coverage.items() if members]
        if covered_themes:
            rationale_parts.append(f"The team covers key themes: {', '.join(covered_themes[:3])}.")
        
        # Complementarity
        if complementarity > 0.6:
            rationale_parts.append("Team members have complementary expertise, reducing redundancy.")
        elif complementarity < 0.4:
            rationale_parts.append("Team members share some expertise, enabling strong collaboration.")
        
        # Collaboration
        if collaboration > 0.6:
            rationale_parts.append("Team members have prior collaboration history, indicating strong working relationships.")
        elif collaboration > 0.3:
            rationale_parts.append("Team members share research interests, facilitating collaboration.")
        
        # Individual strengths
        top_member = team[0] if team else None
        if top_member:
            top_expertise = ', '.join(self.faculty_members[top_member].expertise_areas[:2])
            rationale_parts.append(f"{top_member} brings expertise in {top_expertise}.")
        
        return " ".join(rationale_parts)
    
    def _generate_rationale_with_llm(self, team: List[str], proposal_call: ProposalCall,
                                    coverage: Dict, complementarity: float,
                                    collaboration: float) -> str:
        """Generate rationale using LLM"""
        import os
        import json
        
        # Get team member details
        team_details = []
        for member in team:
            faculty = self.faculty_members.get(member)
            if faculty:
                team_details.append({
                    "name": member,
                    "department": faculty.department,
                    "expertise": faculty.expertise_areas[:5],
                    "research_interests": faculty.research_interests[:200] if faculty.research_interests else ""
                })
        
        # Get coverage summary
        covered_themes = [theme for theme, members in coverage.items() if members]
        
        # Build prompt
        prompt = f"""Generate a concise, professional rationale (2-3 sentences) for why this team is well-suited for this research proposal.

Proposal: {proposal_call.title}
Key Themes: {', '.join(proposal_call.key_themes[:5])}
Required Expertise: {', '.join(proposal_call.required_expertise[:5])}

Team Members ({len(team)}):
{chr(10).join([f"- {m['name']} ({m['department']}): {', '.join(m['expertise'][:3])}" for m in team_details])}

Team Metrics:
- Complementarity Score: {complementarity:.2f} (higher = more complementary)
- Collaboration Potential: {collaboration:.2f} (higher = better collaboration history)
- Coverage: {len(covered_themes)} themes covered

Write a brief rationale explaining:
1. Why this team composition is effective
2. How members complement each other
3. Key strengths for this proposal

Return ONLY the rationale text, no labels or formatting:"""

        try:
            from openai import OpenAI
            # Use llm_client if it's an API key, otherwise get from env
            api_key = self.llm_client if isinstance(self.llm_client, str) else os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OpenAI API key not available")
            
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing research teams and writing professional rationales for team recommendations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            rationale = response.choices[0].message.content.strip()
            return rationale
            
        except Exception as e:
            raise e


class TeamMatchingSystem:
    """
    Main system that orchestrates the team matching process.
    """
    
    def __init__(self, faculty_members: List[FacultyMember], llm_client=None):
        self.analyzer = LLMProposalAnalyzer(llm_client)
        self.extractor = FacultyExpertiseExtractor(llm_client)
        self.recommender = TeamRecommender(faculty_members, llm_client=llm_client)
        self.faculty_members = faculty_members
    
    def process_proposal_call(self, title: str, synopsis: str, 
                            num_recommendations: int = 5) -> Dict:
        """
        Main method: Process a new proposal call and generate team recommendations.
        """
        # Step 1: Analyze proposal call
        proposal_call = self.analyzer.analyze_proposal_call(title, synopsis)
        
        # Step 2: Recommend teams
        recommendations = self.recommender.recommend_teams(
            proposal_call, num_recommendations
        )
        
        return {
            'proposal_analysis': proposal_call.to_dict(),
            'recommendations': [r.to_dict() for r in recommendations]
        }
    
    def add_faculty_member(self, faculty: FacultyMember):
        """Add a new faculty member to the system"""
        self.faculty_members.append(faculty)
        self.recommender = TeamRecommender(self.faculty_members)
    
    def export_results(self, results: Dict, filename: str):
        """Export results to JSON file"""
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)

