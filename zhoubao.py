# 导入所需的库
import streamlit as st
from openai import OpenAI
from datetime import datetime, timedelta
import json
import time

# 设置页面标题和布局
st.set_page_config(page_title="AI周报生成神器 - 智能整理版", page_icon="📊", layout="wide")
st.title("📊 AI周报生成神器 - 智能整理版")
st.caption("💡 连接系统 → 智能整理 → 确认内容 → 生成专业周报")

# 初始化session state
if 'current_step' not in st.session_state:
    st.session_state.current_step = 1  # 1:连接 2:整理 3:确认 4:生成
if 'user_context' not in st.session_state:
    st.session_state.user_context = {}
if 'extracted_content' not in st.session_state:
    st.session_state.extracted_content = {"confirmed": [], "pending": []}

# 模拟数据
DEBUG_DATA = {
    "dingtalk_messages": {
        "技术开发群": [
            "周一10:30 - 张三：@小王 API性能问题有进展吗？",
            "周一11:15 - 小王：正在优化数据库查询，发现索引需要重建",
            "周一14:00 - 小王：性能从200ms优化到80ms，提升了60%",
            "周二09:20 - 李四：@小王 代码评审完成了，有几个小建议",
            "周二11:00 - 小王：修复了评审提到的3个问题，增加了单元测试",
            "周三15:30 - 王五：测试环境部署好了，可以开始联调",
            "周四10:00 - 小王：联调完成，解决了2个接口兼容性问题",
            "周五16:00 - 小王：本周开发任务全部完成，准备下周上线"
        ],
        "项目A组": [
            "周三09:00 - 项目经理：@所有人 需求评审会议安排在10点",
            "周三11:30 - 小王：完成了用户管理模块的接口开发",
            "周四16:00 - 李四：测试环境部署完成",
            "周五14:30 - 小王：联调测试通过，准备下周上线"
        ]
    },
    "work_emails": {
        "技术总监": [
            "主题：技术方案评审 - 决定采用微服务架构，技术栈确定为Spring Cloud",
            "主题：代码质量报告 - 测试覆盖率85%，发现5个待优化点",
            "主题：性能优化结果 - 响应时间提升40%，内存占用降低30%"
        ],
        "项目经理": [
            "主题：项目进度汇报 - 后端开发完成80%，前端完成60%",
            "主题：客户需求变更 - 新增了3个功能点，需要调整排期",
            "主题：下周工作计划 - 明确了优先级和交付时间"
        ]
    }
}

# 连接接口的函数
def connect_and_fetch_data():
    """模拟连接API并获取数据"""
    with st.spinner("🔄 正在连接系统并获取数据..."):
        time.sleep(2)
        return DEBUG_DATA["dingtalk_messages"], DEBUG_DATA["work_emails"]

# 智能整理函数
def intelligent_organization(messages, emails, user_context):
    """AI智能整理工作内容"""
    with st.spinner("🤖 AI正在智能分析工作内容..."):
        time.sleep(3)
        
        # 模拟AI整理结果
        organized_content = {
            "confirmed": [
                {
                    "content": "完成用户登录模块开发，性能从200ms优化到80ms",
                    "source": "技术开发群消息",
                    "confidence": "高",
                    "project": "用户管理系统"
                },
                {
                    "content": "参与技术方案评审，决定采用微服务架构",
                    "source": "技术总监邮件",
                    "confidence": "高", 
                    "project": "系统架构升级"
                },
                {
                    "content": "完成代码评审和问题修复，增加单元测试",
                    "source": "技术开发群消息",
                    "confidence": "高",
                    "project": "代码质量提升"
                }
            ],
            "pending": [
                {
                    "content": "协助测试环境部署和联调",
                    "source": "项目A组消息", 
                    "confidence": "中",
                    "project": "项目A",
                    "need_confirm": True,
                    "question": "这是您本周主要负责的工作吗？"
                },
                {
                    "content": "学习React 18新特性并计划应用",
                    "source": "补充内容",
                    "confidence": "低", 
                    "project": "技术学习",
                    "need_confirm": True,
                    "question": "这个学习内容需要写入周报吗？"
                }
            ]
        }
        
        return organized_content

# 侧边栏 - 始终显示的用户信息配置
with st.sidebar:
    st.header("👤 我的信息")
    
    # 用户基本信息
    user_name = st.text_input("我的称呼:", value="小王", help="用于识别聊天记录中提到的您")
    main_projects = st.text_input(
        "本周主要项目关键词:", 
        value="用户管理系统,系统架构升级", 
        help="用逗号分隔，如：项目A,产品B,技术优化"
    )
    
    # 角色和行业
    user_role = st.selectbox("我的角色:", ["技术开发", "产品经理", "设计师", "项目经理"])
    user_industry = st.selectbox("所在行业:", ["互联网/科技", "金融", "教育", "医疗", "制造业"])
    
    # 保存用户上下文
    if st.button("💾 保存我的信息", use_container_width=True):
        st.session_state.user_context = {
            "name": user_name,
            "projects": [p.strip() for p in main_projects.split(",")],
            "role": user_role,
            "industry": user_industry
        }
        st.success("信息已保存！")

# 根据当前步骤显示不同内容
if st.session_state.current_step == 1:
    # 步骤1: 系统连接
    st.header("🔌 第一步：连接工作系统")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💬 钉钉连接")
        dingtalk_api_key = st.text_input("企业CorpId:", value="ding1234567890")
        dingtalk_secret = st.text_input("AppSecret:", type="password", value="secret123")
        dingtalk_groups = st.multiselect(
            "选择群聊:",
            ["技术开发群", "项目A组", "产品设计群"],
            default=["技术开发群", "项目A组"]
        )
    
    with col2:
        st.subheader("📧 邮件连接") 
        email_server = st.selectbox("服务器类型:", ["IMAP", "Exchange", "Gmail API"])
        email_address = st.text_input("邮箱地址:", value="wang@company.com")
        email_password = st.text_input("密码:", type="password", value="password123")
    
    # 时间范围选择
    st.subheader("📅 选择时间范围")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("开始日期:", datetime.now() - timedelta(days=7))
    with col2:
        end_date = st.date_input("结束日期:", datetime.now())
    
    if st.button("🔗 连接并获取数据", type="primary", use_container_width=True):
        dingtalk_data, email_data = connect_and_fetch_data()
        st.session_state.dingtalk_data = dingtalk_data
        st.session_state.email_data = email_data
        st.session_state.current_step = 2
        st.rerun()

elif st.session_state.current_step == 2:
    # 步骤2: 智能整理
    st.header("🤖 第二步：智能整理工作内容")
    
    # 显示用户信息
    if st.session_state.user_context:
        st.info(f"👤 **{st.session_state.user_context['name']}** | "
               f"🎯 **{', '.join(st.session_state.user_context['projects'])}** | "
               f"💼 **{st.session_state.user_context['role']}**")
    
    # 显示原始数据预览
    with st.expander("📊 原始数据预览", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.write("**钉钉消息:**")
            for group, messages in st.session_state.dingtalk_data.items():
                st.write(f"**{group}:**")
                for msg in messages[:3]:  # 只显示前3条
                    st.write(f"• {msg}")
        with col2:
            st.write("**工作邮件:**")
            for sender, emails in st.session_state.email_data.items():
                st.write(f"**{sender}:**")
                for email in emails[:2]:  # 只显示前2条
                    st.write(f"• {email}")
    
    # 开始整理按钮
    if st.button("🧠 AI智能整理", type="primary", use_container_width=True):
        organized_data = intelligent_organization(
            st.session_state.dingtalk_data,
            st.session_state.email_data,
            st.session_state.user_context
        )
        st.session_state.extracted_content = organized_data
        st.session_state.current_step = 3
        st.rerun()

elif st.session_state.current_step == 3:
    # 步骤3: 内容确认
    st.header("✅ 第三步：确认工作内容")
    
    st.success("AI已智能分析您的工作内容，请确认以下信息：")
    
    # 高置信度内容（直接确认）
    if st.session_state.extracted_content["confirmed"]:
        st.subheader("🎯 确认的工作内容")
        for i, item in enumerate(st.session_state.extracted_content["confirmed"]):
            col1, col2, col3 = st.columns([6, 2, 2])
            with col1:
                st.markdown(f"**{item['content']}**")
                st.caption(f"来源：{item['source']} | 项目：{item['project']}")
            with col2:
                st.success("✅ 已确认")
            with col3:
                if st.button("修改", key=f"edit_confirmed_{i}"):
                    # 这里可以实现编辑功能
                    pass
    
    # 需要确认的内容
    if st.session_state.extracted_content["pending"]:
        st.subheader("❓ 请确认以下内容")
        for i, item in enumerate(st.session_state.extracted_content["pending"]):
            with st.container():
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{item['content']}**")
                    st.caption(f"来源：{item['source']} | 项目：{item['project']}")
                    st.info(f"💡 {item['question']}")
                with col2:
                    if st.button("✅ 确认", key=f"confirm_{i}", use_container_width=True):
                        # 移动到确认列表
                        st.session_state.extracted_content["confirmed"].append(item)
                        st.session_state.extracted_content["pending"].pop(i)
                        st.rerun()
                st.divider()
    
    # 添加补充内容
    st.subheader("➕ 补充其他工作内容")
    additional_content = st.text_area(
        "添加未识别到的工作内容:",
        placeholder="例如：参加的培训、学习的技能、协助同事的工作等...",
        height=100
    )
    
    if st.button("➡️ 生成周报", type="primary", use_container_width=True):
        if additional_content:
            st.session_state.extracted_content["confirmed"].append({
                "content": additional_content,
                "source": "手动补充",
                "confidence": "高",
                "project": "其他工作"
            })
        st.session_state.current_step = 4
        st.rerun()

elif st.session_state.current_step == 4:
    # 步骤4: 生成周报
    st.header("🚀 第四步：生成周报")
    
    # 周报配置选项
    col1, col2 = st.columns(2)
    with col1:
        report_style = st.selectbox("周报风格:", ["专业正式", "简洁明了", "技术详细", "向上汇报"])
        word_count = st.slider("字数要求:", 500, 1000, 700)
    with col2:
        focus_areas = st.multiselect(
            "重点突出:", 
            ["技术成果", "业务价值", "个人成长", "问题解决", "团队协作"],
            default=["技术成果", "业务价值"]
        )
        include_metrics = st.checkbox("包含数据指标", value=True)
    
    if st.button("✨ 生成最终周报", type="primary", use_container_width=True):
        # 准备生成数据
        confirmed_content = "\n".join(
            [f"- {item['content']} ({item['project']})" 
             for item in st.session_state.extracted_content["confirmed"]]
        )
        
        with st.spinner("AI正在生成专业周报..."):
            try:
                # 这里应该是实际的AI生成代码
                prompt = f"""
请根据以下工作内容生成一份专业周报：

用户信息：
- 姓名：{st.session_state.user_context['name']}
- 角色：{st.session_state.user_context['role']} 
- 主要项目：{', '.join(st.session_state.user_context['projects'])}
- 行业：{st.session_state.user_context['industry']}

工作内容：
{confirmed_content}

生成要求：
- 风格：{report_style}
- 重点突出：{', '.join(focus_areas)}
- 字数：{word_count}字左右
- 使用专业术语，体现{st.session_state.user_context['role']}角色的专业性
- 结构清晰，包含：本周概要、重点成果、工作详情、下周计划
"""
                
                # 模拟AI生成结果
                ai_report = f"""
# 📊 本周工作周报 - {st.session_state.user_context['name']}
**生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**风格：** {report_style} | **重点：** {', '.join(focus_areas)}

## 🎯 本周概要
本周主要专注于{', '.join(st.session_state.user_context['projects'])}项目的开发和优化工作，取得了显著的技术成果和项目进展。

## 💻 重点成果
### 用户管理系统开发
- 成功完成用户登录模块的开发，接口性能从200ms优化到80ms，提升60%
- 通过代码评审，修复了3个关键问题，增加了完整的单元测试覆盖
- 完成了测试环境部署和联调测试，解决了2个接口兼容性问题

### 系统架构升级  
- 参与技术方案评审，决定采用微服务架构和Spring Cloud技术栈
- 学习了新的技术方案，为后续架构升级做好准备

## 📈 工作详情
### 技术开发工作
- 数据库查询优化，重建索引提升查询效率
- 代码质量提升，测试覆盖率达标
- 系统性能优化，内存占用降低

### 项目协作
- 参与需求评审和项目计划讨论
- 与测试团队协作完成联调测试
- 准备下周上线相关文档和方案

## 🎯 下周计划
1. 完成用户管理系统的上线部署
2. 进行系统性能压测和监控配置
3. 开始新功能的开发准备工作
4. 参与技术分享和团队学习

---
*基于{len(st.session_state.extracted_content['confirmed'])}项确认工作内容生成*
"""
                
                st.session_state.generated_report = ai_report
                st.success("✅ 周报生成成功！")
                
            except Exception as e:
                st.error(f"生成失败：{str(e)}")
    
    # 显示生成的周报
    if st.session_state.generated_report:
        st.write("---")
        st.subheader("📄 生成的周报内容")
        st.markdown(st.session_state.generated_report)
        
        # 操作按钮
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                label="📥 下载周报",
                data=st.session_state.generated_report,
                file_name=f"周报_{datetime.now().strftime('%Y%m%d')}.md",
                mime="text/markdown",
                use_container_width=True
            )
        with col2:
            if st.button("🔄 重新开始", use_container_width=True):
                # 重置状态
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()

# 步骤导航
st.sidebar.write("---")
st.sidebar.subheader("🗺️ 当前进度")
steps = ["系统连接", "智能整理", "内容确认", "生成周报"]
for i, step in enumerate(steps, 1):
    status = "✅" if i < st.session_state.current_step else "➡️" if i == st.session_state.current_step else "⏳"
    st.sidebar.write(f"{status} 步骤{i}: {step}")

# 页脚
st.write("---")
st.caption("✨ AI周报生成神器 - 智能整理版 | 四步生成专业周报")