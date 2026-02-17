"""
Web Application for Faculty Team Matching System
Upload proposal PDF, extract requirements with LLM, and generate team recommendations
"""

import streamlit as st
import os
import json
from datetime import datetime
import tempfile
from pathlib import Path

# Set page config
st.set_page_config(
    page_title="UA Faculty Team Matcher",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import our modules
from team_matcher import TeamMatchingSystem, FacultyMember
from openai_integration import create_openai_system
from faculty_data_collector import convert_to_faculty_objects, load_ua_faculty
from openalex_author_fetcher import update_ua_faculty_from_openalex


def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF file"""
    # Try pdfplumber first (better for complex PDFs)
    try:
        import pdfplumber
        text = ""
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if text.strip():
            return text
    except ImportError:
        pass
    except Exception as e:
        st.warning(f"pdfplumber 读取失败: {e}，尝试 PyPDF2...")
    
    # Fallback to PyPDF2
    try:
        import PyPDF2
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        if text.strip():
            return text
    except ImportError:
        st.error("需要安装 PDF 处理库: pip install PyPDF2 或 pip install pdfplumber")
        return None
    except Exception as e:
        st.error(f"PDF 读取错误: {e}")
        return None
    
    if not text.strip():
        st.error("无法从PDF提取文本，可能是扫描版PDF")
        return None
    
    return text


def validate_api_key(api_key):
    """验证 API key 格式"""
    if not api_key:
        return False, "API Key 为空"
    api_key = api_key.strip()
    if not api_key.startswith('sk-'):
        return False, "API Key 格式不正确（应以 'sk-' 开头）"
    if len(api_key) < 20:
        return False, "API Key 长度不正确"
    return True, api_key


def extract_proposal_info_with_llm(pdf_text, api_key):
    """使用 LLM 从 PDF 文本中提取提案信息"""
    try:
        # 验证和清理 API key
        is_valid, cleaned_key = validate_api_key(api_key)
        if not is_valid:
            st.error(f"API Key 验证失败: {cleaned_key}")
            return None
        
        from openai import OpenAI
        client = OpenAI(api_key=cleaned_key)
        
        # Limit text length to avoid token limits
        text_sample = pdf_text[:4000] if len(pdf_text) > 4000 else pdf_text
        
        prompt = f"""从以下提案文档中提取关键信息。

提案文档内容:
{text_sample}

请提取以下信息并以 JSON 格式返回:
{{
  "title": "提案标题",
  "synopsis": "提案摘要/描述（2-3段）",
  "key_themes": ["主题1", "主题2", ...],
  "required_expertise": ["专业知识1", "专业知识2", ...],
  "team_size_range": [最小人数, 最大人数],
  "deadline": "截止日期（如果有）",
  "budget": "预算信息（如果有）"
}}

只返回 JSON，不要其他文字:"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一个专业的提案分析专家。从文档中提取结构化信息，返回有效的JSON格式。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        content = response.choices[0].message.content.strip()
        content = content.replace('```json', '').replace('```', '').strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback: try to extract manually
            return {
                "title": "Extracted Proposal",
                "synopsis": pdf_text[:500],
                "key_themes": [],
                "required_expertise": [],
                "team_size_range": [3, 6]
            }
            
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "invalid_api_key" in error_msg.lower():
            st.error("❌ API Key 无效或已过期。请检查：\n"
                    "1. API Key 是否正确（应以 'sk-' 开头）\n"
                    "2. 是否包含多余的空格或字符\n"
                    "3. API Key 是否已过期\n"
                    "4. 访问 https://platform.openai.com/account/api-keys 获取新 Key")
        elif "429" in error_msg or "rate_limit" in error_msg.lower():
            st.warning("⚠️ API 调用频率过高，请稍后再试")
        else:
            st.error(f"LLM 提取错误: {error_msg}")
        return None


def analyze_faculty_with_llm(faculty_list, proposal_info, api_key):
    """使用 LLM 分析教师数据并提取关键信息"""
    try:
        # 验证和清理 API key
        is_valid, cleaned_key = validate_api_key(api_key)
        if not is_valid:
            st.error(f"API Key 验证失败: {cleaned_key}")
            return None
        
        from openai import OpenAI
        client = OpenAI(api_key=cleaned_key)
        
        # 准备教师摘要
        faculty_summary = []
        for f in faculty_list[:10]:  # 限制数量避免token过多
            faculty_summary.append({
                "name": f.name,
                "department": f.department,
                "expertise": f.expertise_areas[:5],
                "research": f.research_interests[:200] if f.research_interests else ""
            })
        
        prompt = f"""分析以下教师数据，针对提案需求提取关键信息。

提案需求:
标题: {proposal_info.get('title', '')}
主题: {', '.join(proposal_info.get('key_themes', [])[:5])}
所需专业知识: {', '.join(proposal_info.get('required_expertise', [])[:5])}

教师数据:
{json.dumps(faculty_summary, ensure_ascii=False, indent=2)}

请分析并返回 JSON:
{{
  "relevant_faculty": ["教师姓名1", "教师姓名2", ...],  // 与提案相关的教师
  "expertise_gaps": ["缺失的专业知识1", ...],  // 缺失的专业知识
  "recommended_team_size": 建议的团队规模,
  "analysis": "分析总结（2-3句话）"
}}

只返回 JSON:"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是研究团队分析专家。分析教师数据与提案需求的匹配度。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        content = response.choices[0].message.content.strip()
        content = content.replace('```json', '').replace('```', '').strip()
        
        try:
            return json.loads(content)
        except:
            return {"relevant_faculty": [], "expertise_gaps": [], "recommended_team_size": 5, "analysis": ""}
            
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "invalid_api_key" in error_msg.lower():
            st.error("❌ API Key 无效或已过期")
        else:
            st.warning(f"LLM 分析错误: {error_msg}")
        return None


def generate_collaboration_mechanism_llm(results, proposal_info, api_key):
    """使用 LLM 生成合作机制说明"""
    try:
        # 验证和清理 API key
        is_valid, cleaned_key = validate_api_key(api_key)
        if not is_valid:
            return f"API Key 验证失败: {cleaned_key}"
        
        from openai import OpenAI
        client = OpenAI(api_key=cleaned_key)
        
        teams_info = []
        for i, rec in enumerate(results.get('recommendations', [])[:3], 1):
            teams_info.append(f"""
团队 {i}:
- 成员: {', '.join(rec['team_members'])}
- 评分: {rec['confidence']:.2f}
- 互补性: {rec['complementarity_score']:.2f}
""")
        
        prompt = f"""基于以下信息，撰写一段合作机制说明（400-500字，中文）：

提案: {proposal_info.get('title', '')}
主题: {', '.join(proposal_info.get('key_themes', [])[:5])}

推荐的团队:
{''.join(teams_info)}

请说明：
1. 这个合作机制如何工作
2. 如何利用LLM和网络科学匹配团队
3. 系统的优势
4. 如何帮助快速响应资助机会

要求：专业、清晰、有说服力。"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是学术研究管理专家，擅长介绍研究合作机制。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"生成合作机制说明时出错: {e}"


def main():
    st.title("🔥 UA Faculty Team Matching System")
    st.markdown("上传提案PDF，使用LLM分析需求并自动匹配最佳团队")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ 设置")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv('OPENAI_API_KEY', ''),
            help="输入您的 OpenAI API Key（应以 'sk-' 开头）",
            placeholder="sk-..."
        )
        
        if api_key:
            # 清理 API key（去除首尾空格）
            api_key = api_key.strip()
            is_valid, result = validate_api_key(api_key)
            if is_valid:
                os.environ['OPENAI_API_KEY'] = result
                st.success("✓ API Key 已设置（格式正确）")
            else:
                st.error(f"❌ API Key 格式错误: {result}")
                st.info("💡 提示：API Key 应以 'sk-' 开头，可在 https://platform.openai.com/account/api-keys 获取")
        else:
            st.warning("⚠️ 请设置 API Key")
        
        st.divider()
        
        # Faculty data management
        st.header("👥 教师数据")
        faculty_count = len(load_ua_faculty())
        st.info(f"当前有 {faculty_count} 位教师数据")
        
        if st.button("🔄 从 OpenAlex 更新教师数据"):
            with st.spinner("正在从 OpenAlex 获取数据..."):
                try:
                    update_ua_faculty_from_openalex(use_cache=True, refresh=False)
                    st.success("✓ 更新完成！")
                    st.rerun()
                except Exception as e:
                    st.error(f"更新失败: {e}")
    
    # Main content
    tab1, tab2, tab3 = st.tabs(["📄 上传提案", "📊 查看结果", "📚 使用说明"])
    
    with tab1:
        st.header("上传提案PDF")
        
        uploaded_file = st.file_uploader(
            "选择提案PDF文件",
            type=['pdf'],
            help="上传NSF、NIH或其他资助机构的提案PDF"
        )
        
        if uploaded_file is not None:
            # Display file info
            st.success(f"✓ 已上传: {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
            
            # Extract text from PDF
            with st.spinner("正在从PDF提取文本..."):
                pdf_text = extract_text_from_pdf(uploaded_file)
            
            if pdf_text:
                st.text_area("提取的文本（预览）", pdf_text[:1000], height=200)
                
                if st.button("🚀 开始分析", type="primary"):
                    if not api_key:
                        st.error("请先在侧边栏设置 OpenAI API Key")
                    else:
                        # Step 1: Extract proposal info with LLM
                        with st.spinner("🤖 步骤 1/4: 使用LLM提取提案信息..."):
                            proposal_info = extract_proposal_info_with_llm(pdf_text, api_key)
                        
                        if proposal_info:
                            st.success("✓ 提案信息提取完成")
                            
                            # Display extracted info
                            with st.expander("📋 提取的提案信息", expanded=True):
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**标题:**", proposal_info.get('title', 'N/A'))
                                    st.write("**主题:**", ', '.join(proposal_info.get('key_themes', [])))
                                with col2:
                                    st.write("**所需专业知识:**", ', '.join(proposal_info.get('required_expertise', [])))
                                    team_size = proposal_info.get('team_size_range', [3, 6])
                                    st.write("**团队规模:**", f"{team_size[0]}-{team_size[1]} 人")
                                
                                st.write("**摘要:**")
                                st.write(proposal_info.get('synopsis', 'N/A'))
                            
                            # Step 2: Load faculty data
                            with st.spinner("👥 步骤 2/4: 加载教师数据..."):
                                faculty = convert_to_faculty_objects()
                            
                            if faculty:
                                st.success(f"✓ 加载了 {len(faculty)} 位教师")
                                
                                # Step 3: Analyze faculty with LLM
                                with st.spinner("🤖 步骤 3/4: 使用LLM分析教师数据..."):
                                    faculty_analysis = analyze_faculty_with_llm(faculty, proposal_info, api_key)
                                
                                if faculty_analysis:
                                    st.success("✓ 教师数据分析完成")
                                    
                                    with st.expander("📊 教师数据分析结果", expanded=True):
                                        st.write("**分析总结:**", faculty_analysis.get('analysis', 'N/A'))
                                        st.write("**相关教师:**", ', '.join(faculty_analysis.get('relevant_faculty', [])[:10]))
                                        if faculty_analysis.get('expertise_gaps'):
                                            st.write("**缺失的专业知识:**", ', '.join(faculty_analysis.get('expertise_gaps', [])))
                                
                                # Step 4: Generate team recommendations
                                with st.spinner("🎯 步骤 4/4: 生成团队推荐..."):
                                    # 清理 API key
                                    cleaned_key = api_key.strip() if api_key else None
                                    system = create_openai_system(faculty, api_key=cleaned_key)
                                    
                                    synopsis = proposal_info.get('synopsis', '')
                                    if not synopsis:
                                        synopsis = pdf_text[:1000]  # Use PDF text if no synopsis
                                    
                                    results = system.process_proposal_call(
                                        proposal_info.get('title', 'Proposal'),
                                        synopsis,
                                        num_recommendations=5
                                    )
                                
                                st.success("✓ 团队推荐生成完成")
                                
                                # Generate collaboration mechanism
                                with st.spinner("✍️ 生成合作机制说明..."):
                                    collaboration_text = generate_collaboration_mechanism_llm(
                                        results, proposal_info, api_key
                                    )
                                
                                # Store results in session state
                                st.session_state['results'] = results
                                st.session_state['proposal_info'] = proposal_info
                                st.session_state['collaboration_text'] = collaboration_text
                                st.session_state['faculty_analysis'] = faculty_analysis
                                
                                st.balloons()
                                st.success("🎉 分析完成！请查看'查看结果'标签页")
                            else:
                                st.error("无法加载教师数据")
                        else:
                            st.error("提案信息提取失败")
            else:
                st.error("PDF文本提取失败")
    
    with tab2:
        st.header("📊 分析结果")
        
        if 'results' not in st.session_state:
            st.info("👆 请先在上传提案标签页上传并分析提案")
        else:
            results = st.session_state['results']
            proposal_info = st.session_state.get('proposal_info', {})
            collaboration_text = st.session_state.get('collaboration_text', '')
            faculty_analysis = st.session_state.get('faculty_analysis', {})
            
            # Summary
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("提案主题数", len(proposal_info.get('key_themes', [])))
            with col2:
                st.metric("所需专业知识", len(proposal_info.get('required_expertise', [])))
            with col3:
                st.metric("推荐团队数", len(results.get('recommendations', [])))
            with col4:
                st.metric("参与教师", len(convert_to_faculty_objects()))
            
            st.divider()
            
            # Team Recommendations
            st.subheader("👥 推荐的团队")
            
            for i, rec in enumerate(results.get('recommendations', []), 1):
                with st.expander(f"团队 #{i} (评分: {rec['confidence']:.2f})", expanded=(i==1)):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write("**成员:**")
                        for j, member in enumerate(rec['team_members'], 1):
                            st.write(f"{j}. {member}")
                        
                        st.write("**推荐理由:**")
                        st.write(rec['rationale'])
                    
                    with col2:
                        st.metric("互补性", f"{rec['complementarity_score']:.2f}")
                        st.metric("合作潜力", f"{rec['collaboration_potential']:.2f}")
                        st.metric("团队规模", len(rec['team_members']))
                        
                        # Expertise coverage
                        st.write("**专业知识覆盖:**")
                        for theme, members in rec['expertise_coverage'].items():
                            if members:
                                st.caption(f"• {theme}: {', '.join(members)}")
            
            st.divider()
            
            # Collaboration Mechanism
            st.subheader("🤝 合作机制")
            st.write(collaboration_text)
            
            st.divider()
            
            # Download results
            st.subheader("💾 下载结果")
            
            col1, col2 = st.columns(2)
            with col1:
                # JSON download
                json_str = json.dumps({
                    'proposal_info': proposal_info,
                    'results': results,
                    'collaboration_mechanism': collaboration_text,
                    'faculty_analysis': faculty_analysis,
                    'generated_at': datetime.now().isoformat()
                }, indent=2, ensure_ascii=False)
                
                st.download_button(
                    label="📥 下载 JSON 报告",
                    data=json_str,
                    file_name=f"team_match_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col2:
                # Text report
                text_report = f"""
FIRE 提案团队匹配报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

提案信息:
标题: {proposal_info.get('title', 'N/A')}
主题: {', '.join(proposal_info.get('key_themes', []))}

团队推荐:
{chr(10).join([f'团队 {i}: {", ".join(r["team_members"])}' for i, r in enumerate(results.get('recommendations', []), 1)])}

合作机制:
{collaboration_text}
"""
                st.download_button(
                    label="📥 下载文本报告",
                    data=text_report,
                    file_name=f"team_match_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
    
    with tab3:
        st.header("📚 使用说明")
        
        st.markdown("""
        ### 功能特点
        
        1. **PDF 上传与解析**
           - 支持上传提案PDF文件
           - 自动提取文本内容
        
        2. **LLM 智能分析**
           - 使用 OpenAI GPT-4o-mini 从PDF中提取提案信息
           - 分析教师数据与提案需求的匹配度
           - 生成个性化的团队推荐理由
        
        3. **团队推荐**
           - 基于网络科学的团队匹配算法
           - 考虑专业知识覆盖、互补性、合作潜力
           - 生成多个团队组合方案
        
        4. **合作机制说明**
           - 使用LLM生成专业的合作机制介绍
           - 说明系统如何工作及其优势
        
        ### 使用步骤
        
        1. 在侧边栏设置 OpenAI API Key
        2. 上传提案PDF文件
        3. 点击"开始分析"按钮
        4. 等待系统完成分析（约1-2分钟）
        5. 在"查看结果"标签页查看推荐团队
        6. 下载JSON或文本报告
        
        ### 系统要求
        
        - OpenAI API Key（用于LLM分析）
        - Python 3.8+
        - 依赖包：streamlit, openai, PyPDF2/pdfplumber
        
        ### 技术架构
        
        - **前端**: Streamlit Web界面
        - **后端**: Python + OpenAI API
        - **数据**: OpenAlex API + 本地数据库
        - **算法**: 网络科学 + LLM分析
        """)


if __name__ == "__main__":
    main()

