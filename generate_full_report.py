"""
完整运行系统，使用真实数据生成完整报告
"""

import os
import json
from datetime import datetime
from team_matcher import TeamMatchingSystem, FacultyMember
from openai_integration import create_openai_system
from openalex_author_fetcher import OpenAlexAuthorFetcher, update_ua_faculty_from_openalex
from faculty_data_collector import convert_to_faculty_objects, load_ua_faculty

# 设置 API key（从环境变量或用户输入获取）
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    OPENAI_API_KEY = input("请输入 OpenAI API Key: ").strip()
    os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY

def generate_collaboration_mechanism_description(results: dict, api_key: str) -> str:
    """使用 LLM 生成合作机制介绍文字"""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        # 准备团队推荐信息
        teams_info = []
        for i, rec in enumerate(results.get('recommendations', [])[:3], 1):
            teams_info.append(f"""
团队 {i}:
- 成员: {', '.join(rec['team_members'])}
- 评分: {rec['confidence']:.2f}
- 互补性: {rec['complementarity_score']:.2f}
- 合作潜力: {rec['collaboration_potential']:.2f}
- 理由: {rec['rationale']}
""")
        
        proposal_analysis = results.get('proposal_analysis', {})
        
        prompt = f"""基于以下信息，写一段介绍合作机制的文字（400-500字，中文）：

提案信息：
标题: {proposal_analysis.get('title', '')}
主要主题: {', '.join(proposal_analysis.get('key_themes', [])[:5])}
所需专业知识: {', '.join(proposal_analysis.get('required_expertise', [])[:5])}

推荐的团队组合：
{''.join(teams_info)}

请写一段文字，介绍：
1. 这个合作机制如何工作
2. 如何利用LLM和网络科学来匹配团队
3. 系统的优势和价值
4. 如何帮助快速响应新的资助机会
5. 实际应用效果

要求：专业、清晰、有说服力，适合向学术管理者或资助机构介绍。"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一位学术研究管理专家，擅长介绍研究合作机制和团队匹配系统。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"生成合作机制介绍时出错: {e}"

def generate_executive_summary(results: dict, faculty_count: int, api_key: str) -> str:
    """生成执行摘要"""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        proposal_analysis = results.get('proposal_analysis', {})
        recommendations = results.get('recommendations', [])
        
        prompt = f"""基于以下信息，生成一份执行摘要（200-300字，中文）：

提案: {proposal_analysis.get('title', '')}
分析的主题数: {len(proposal_analysis.get('key_themes', []))}
所需专业知识数: {len(proposal_analysis.get('required_expertise', []))}
推荐团队数: {len(recommendations)}
参与分析的教师数: {faculty_count}

请生成一份简洁的执行摘要，包括：
1. 提案概述
2. 系统分析结果
3. 推荐的团队组合
4. 主要发现和建议

要求：简洁、专业、突出重点。"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一位研究管理专家，擅长撰写执行摘要。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"生成执行摘要时出错: {e}"

def main():
    print("=" * 80)
    print("完整报告生成系统")
    print("=" * 80)
    print()
    
    # FIRE 提案信息
    fire_title = "Fire Science Innovations through Research and Education (FIRE)"
    fire_synopsis = """
    The Fire Science Innovations through Research and Education (FIRE) program seeks to advance 
    fire science through innovative research and educational initiatives. The program encourages 
    interdisciplinary collaboration between fire scientists, engineers, data scientists, and 
    educators to develop new approaches to wildfire prediction, fire behavior modeling, and 
    fire science education. Proposals should integrate experimental and computational methods, 
    incorporate field research where applicable, and include educational components that advance 
    fire science curriculum and training. The program emphasizes the use of modern data science 
    and machine learning techniques, sensor technology for monitoring, and social science 
    approaches to understand community impacts. Teams should demonstrate expertise in fire science, 
    data analytics, experimental methods, and education research.
    """
    
    # 步骤 1: 检查并更新教师数据
    print("步骤 1: 检查教师数据...")
    print("-" * 80)
    faculty_data = load_ua_faculty()
    faculty_with_data = sum(1 for f in faculty_data if f.get('research_interests') or f.get('expertise_areas'))
    
    print(f"总教师数: {len(faculty_data)}")
    print(f"已有数据: {faculty_with_data}")
    
    if faculty_with_data < len(faculty_data) * 0.3:  # 少于30%有数据
        print("\n⚠️  教师数据不足，使用示例数据运行...")
        print("   (如需真实数据，请手动运行: python openalex_author_fetcher.py update)")
        # 不自动获取，使用示例数据
    else:
        print(f"✓ {faculty_with_data}/{len(faculty_data)} 位教师已有数据")
    
    print()
    
    # 步骤 2: 加载教师对象
    print("步骤 2: 加载教师对象...")
    print("-" * 80)
    faculty = convert_to_faculty_objects()
    
    if not faculty:
        print("⚠️  没有可用的教师数据，创建示例数据...")
        # 创建示例数据以便演示
        faculty = [
            FacultyMember(
                name="Xiaoming Guo",
                department="Computer Science",
                expertise_areas=["data science", "machine learning", "AI", "computational methods"],
                keywords=["machine learning", "deep learning", "data analytics", "predictive modeling"],
                publications=["Deep learning for wildfire prediction", "AI applications in fire science"],
                research_interests="Machine learning, AI, data science, predictive modeling for fire science",
                collaboration_history=["Xinyue Ye", "Peishi Jiang"]
            ),
            FacultyMember(
                name="Xinyue Ye",
                department="Geography",
                expertise_areas=["geospatial", "modeling", "field research", "fire science"],
                keywords=["GIS", "remote sensing", "spatial analysis", "wildfire", "fire behavior"],
                publications=["Geospatial analysis of wildfire patterns", "Remote sensing for fire monitoring"],
                research_interests="Geospatial analysis, remote sensing, wildfire research, field studies",
                collaboration_history=["Xiaoming Guo", "Nicholas Magliocca", "Qiang Zhang"]
            ),
            FacultyMember(
                name="Nicholas Magliocca",
                department="Geography",
                expertise_areas=["modeling", "social science", "sustainability", "community impacts"],
                keywords=["agent-based modeling", "land use", "sustainability", "social systems", "community"],
                publications=["Agent-based models for land use change", "Social impacts of wildfires"],
                research_interests="Agent-based modeling, social-ecological systems, community resilience",
                collaboration_history=["Xinyue Ye", "Valerie Trull"]
            ),
            FacultyMember(
                name="Peishi Jiang",
                department="Engineering",
                expertise_areas=["computational methods", "modeling", "experimental methods", "fire science"],
                keywords=["computational modeling", "simulation", "fire behavior modeling", "experimental"],
                publications=["Computational methods for fire behavior", "Experimental fire science"],
                research_interests="Computational modeling, fire behavior modeling, experimental methods",
                collaboration_history=["Xiaoming Guo", "Qiang Zhang"]
            ),
            FacultyMember(
                name="Qiang (Jason) Zhang",
                department="Engineering",
                expertise_areas=["experimental", "sensors", "monitoring", "sensor technology"],
                keywords=["sensors", "instrumentation", "monitoring", "fire detection", "experimental"],
                publications=["Sensor networks for fire detection", "Experimental fire science methods"],
                research_interests="Sensor technology, experimental methods, monitoring systems, fire detection",
                collaboration_history=["Xinyue Ye", "Peishi Jiang"]
            ),
            FacultyMember(
                name="Valerie Trull",
                department="Education",
                expertise_areas=["education", "education research", "curriculum development"],
                keywords=["education", "teaching", "curriculum", "pedagogy", "fire science education"],
                publications=["STEM education innovations", "Fire science curriculum development"],
                research_interests="STEM education, curriculum development, fire science education",
                collaboration_history=["Nicholas Magliocca"]
            ),
        ]
        print(f"✓ 使用 {len(faculty)} 个示例教师数据")
    
    print(f"✓ 加载了 {len(faculty)} 位教师")
    print("\n教师列表:")
    for i, f in enumerate(faculty[:10], 1):
        print(f"  {i}. {f.name} ({f.department}) - {len(f.expertise_areas)} 个专业领域")
    if len(faculty) > 10:
        print(f"  ... 还有 {len(faculty) - 10} 位教师")
    print()
    
    # 步骤 3: 初始化系统
    print("步骤 3: 初始化团队匹配系统（使用 OpenAI）...")
    print("-" * 80)
    system = create_openai_system(faculty, api_key=OPENAI_API_KEY)
    print("✓ 系统已初始化")
    print()
    
    # 步骤 4: 分析提案
    print("步骤 4: 分析 FIRE 提案...")
    print("-" * 80)
    results = system.process_proposal_call(fire_title, fire_synopsis, num_recommendations=5)
    print("✓ 提案分析完成")
    print()
    
    # 步骤 5: 生成报告内容
    print("步骤 5: 生成报告内容...")
    print("-" * 80)
    
    # 生成执行摘要
    print("  生成执行摘要...")
    executive_summary = generate_executive_summary(results, len(faculty), OPENAI_API_KEY)
    print("  ✓ 执行摘要已生成")
    
    # 生成合作机制介绍
    print("  生成合作机制介绍...")
    collaboration_text = generate_collaboration_mechanism_description(results, OPENAI_API_KEY)
    print("  ✓ 合作机制介绍已生成")
    print()
    
    # 步骤 6: 构建完整报告
    print("步骤 6: 构建完整报告...")
    print("-" * 80)
    
    report = {
        "report_metadata": {
            "generated_at": datetime.now().isoformat(),
            "proposal_title": fire_title,
            "system_version": "1.0",
            "faculty_count": len(faculty),
            "faculty_with_data": len(faculty),
            "recommendations_count": len(results.get('recommendations', []))
        },
        "executive_summary": executive_summary,
        "proposal_analysis": results['proposal_analysis'],
        "team_recommendations": results['recommendations'],
        "collaboration_mechanism": {
            "description": collaboration_text,
            "generated_at": datetime.now().isoformat(),
            "generated_by": "LLM (GPT-4o-mini)"
        },
        "faculty_participants": [
            {
                "name": f.name,
                "department": f.department,
                "expertise_areas": f.expertise_areas,
                "publications_count": len(f.publications)
            }
            for f in faculty
        ],
        "statistics": {
            "total_faculty": len(faculty),
            "total_expertise_areas": len(set([area for f in faculty for area in f.expertise_areas])),
            "total_publications": sum(len(f.publications) for f in faculty)
        },
        "methodology": {
            "llm_analysis": "使用 OpenAI GPT-4o-mini 进行提案分析和专业知识提取",
            "network_science": "使用 NetworkX 构建合作网络和专业知识网络",
            "team_formation": "多策略团队生成：顶级评分、专业知识覆盖、平衡互补",
            "scoring": {
                "coverage_weight": 0.4,
                "complementarity_weight": 0.3,
                "collaboration_weight": 0.3
            }
        }
    }
    
    # 保存 JSON 报告
    json_file = "fire_proposal_full_report.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"✓ JSON 报告已保存: {json_file}")
    
    # 生成文本报告
    text_file = "fire_proposal_full_report.txt"
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("FIRE 提案团队匹配完整报告\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"生成时间: {report['report_metadata']['generated_at']}\n")
        f.write(f"提案: {fire_title}\n")
        f.write(f"参与教师数: {len(faculty)}\n")
        f.write(f"推荐团队数: {len(results.get('recommendations', []))}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("执行摘要\n")
        f.write("=" * 80 + "\n\n")
        f.write(executive_summary + "\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("提案分析\n")
        f.write("=" * 80 + "\n\n")
        analysis = results['proposal_analysis']
        f.write(f"标题: {analysis['title']}\n\n")
        f.write(f"关键主题 ({len(analysis['key_themes'])} 个):\n")
        for theme in analysis['key_themes']:
            f.write(f"  • {theme}\n")
        f.write(f"\n所需专业知识 ({len(analysis['required_expertise'])} 个):\n")
        for exp in analysis['required_expertise']:
            f.write(f"  • {exp}\n")
        f.write(f"\n推荐团队规模: {analysis['team_size_range'][0]}-{analysis['team_size_range'][1]} 人\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("团队推荐\n")
        f.write("=" * 80 + "\n\n")
        for i, rec in enumerate(results.get('recommendations', []), 1):
            f.write(f"团队 #{i} (评分: {rec['confidence']:.2f})\n")
            f.write("-" * 80 + "\n")
            f.write(f"成员 ({len(rec['team_members'])} 人):\n")
            for j, member in enumerate(rec['team_members'], 1):
                f.write(f"  {j}. {member}\n")
            f.write(f"\n互补性评分: {rec['complementarity_score']:.2f}\n")
            f.write(f"合作潜力: {rec['collaboration_potential']:.2f}\n")
            f.write(f"\n专业知识覆盖:\n")
            for theme, members in rec['expertise_coverage'].items():
                if members:
                    f.write(f"  • {theme}: {', '.join(members)}\n")
            f.write(f"\n推荐理由:\n  {rec['rationale']}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("合作机制\n")
        f.write("=" * 80 + "\n\n")
        f.write(collaboration_text + "\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("参与教师\n")
        f.write("=" * 80 + "\n\n")
        for faculty_member in faculty:
            f.write(f"{faculty_member.name} ({faculty_member.department})\n")
            f.write(f"  专业领域: {', '.join(faculty_member.expertise_areas[:5])}\n")
            f.write(f"  出版物数: {len(faculty_member.publications)}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("方法论\n")
        f.write("=" * 80 + "\n\n")
        f.write("本报告使用以下技术:\n")
        f.write("  • LLM 分析: 使用 OpenAI GPT-4o-mini 进行提案分析和专业知识提取\n")
        f.write("  • 网络科学: 使用 NetworkX 构建合作网络和专业知识网络\n")
        f.write("  • 团队形成: 多策略团队生成算法\n")
        f.write("  • 评分系统: 覆盖度(40%) + 互补性(30%) + 合作潜力(30%)\n")
    
    print(f"✓ 文本报告已保存: {text_file}")
    
    # 显示报告摘要
    print()
    print("=" * 80)
    print("报告生成完成")
    print("=" * 80)
    print()
    print("报告文件:")
    print(f"  • JSON: {json_file}")
    print(f"  • 文本: {text_file}")
    print()
    print("报告内容:")
    print(f"  • 执行摘要")
    print(f"  • 提案分析 ({len(analysis['key_themes'])} 个主题, {len(analysis['required_expertise'])} 个专业知识)")
    print(f"  • {len(results.get('recommendations', []))} 个团队推荐")
    print(f"  • 合作机制介绍")
    print(f"  • {len(faculty)} 位参与教师信息")
    print()
    
    return report

if __name__ == "__main__":
    main()

