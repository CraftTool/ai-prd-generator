"""
DOCX生成节点
将PRD Markdown文档转换为DOCX格式
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient

from graphs.state import DocxGenInput, DocxGenOutput


def docx_gen_node(
    state: DocxGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DocxGenOutput:
    """
    title: DOCX生成
    desc: 将PRD文档（Markdown格式）转换为专业的DOCX文档并上传到对象存储
    integrations: 文档生成
    """
    ctx = runtime.context
    
    # 初始化文档生成客户端
    client = DocumentGenerationClient()
    
    # 生成文件名（英文）
    import re
    # 移除特殊字符，转换为拼音或英文
    product_name_en = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fa5]', '_', state.product_name)
    # 如果包含中文，使用prd作为文件名
    if re.search(r'[\u4e00-\u9fa5]', product_name_en):
        filename = "prd_document"
    else:
        filename = f"prd_{product_name_en}".lower()
    
    # 生成DOCX
    docx_url = client.create_docx_from_markdown(
        markdown_content=state.final_prd,
        title=filename
    )
    
    return DocxGenOutput(docx_url=docx_url)
