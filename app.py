"""Kael-AI Gradio application."""
from __future__ import annotations
import os
import tempfile
from dotenv import load_dotenv
import gradio as gr
from auth import verify_owner_code
from engine import ChatEngine, ConfigurationError
from knowledge import index_document, retrieve
from media import generate_media
from sandbox import run_python

load_dotenv()
engine = ChatEngine()

def respond(message, history, language):
    if not message or not message.strip():
        return "اكتب رسالة أولاً." if language == "العربية" else "Please enter a message."
    try:
        context = ""
        if os.getenv("ENABLE_RAG", "false").lower() == "true":
            docs = retrieve(message, os.getenv("CHROMA_PATH", "data/chroma"))
            if docs:
                context = "\n\nRelevant knowledge:\n" + "\n---\n".join(docs)
        prompt = ("أجب باللغة العربية بوضوح." if language == "العربية" else
                  "Answer clearly in English.") + context
        return engine.chat(message, history, prompt)
    except ConfigurationError as exc:
        return f"Configuration: {exc}"
    except Exception as exc:
        return f"Request failed: {type(exc).__name__}: {exc}"

def owner_login(code):
    if verify_owner_code(code):
        return "تم التحقق من صلاحية المالك في هذه الجلسة.", True
    return "رمز المالك غير صحيح أو لم يتم ضبطه في إعدادات البيئة.", False

def upload_knowledge(files):
    if not files:
        return "لم يتم اختيار ملفات."
    results = []
    for file in files:
        try:
            count = index_document(file.name, os.getenv("CHROMA_PATH", "data/chroma"))
            results.append(f"{os.path.basename(file.name)}: {count} مقطع")
        except Exception as exc:
            results.append(f"{os.path.basename(file.name)}: فشل - {exc}")
    return "\n".join(results)

def media_action(prompt, kind):
    try:
        return str(generate_media(prompt, kind))
    except Exception as exc:
        return f"Media request failed: {type(exc).__name__}: {exc}"

def code_action(source, is_owner):
    if not is_owner:
        return "يجب التحقق من رمز المالك أولاً."
    try:
        return run_python(source)
    except Exception as exc:
        return str(exc)

with gr.Blocks(title="Kael-AI") as demo:
    gr.Markdown("# Kael-AI\n### Bilingual multimodal AI workspace")
    with gr.Tab("Chat / المحادثة"):
        language = gr.Dropdown(["العربية", "English"], value="العربية", label="Language / اللغة")
        chatbot = gr.Chatbot(height=480)
        msg = gr.Textbox(label="Message", placeholder="اكتب رسالتك هنا...")
        clear = gr.Button("Clear")
        msg.submit(respond, [msg, chatbot, language], [chatbot])
        clear.click(lambda: [], None, chatbot)
    with gr.Tab("Knowledge / الكتب"):
        files = gr.File(file_count="multiple", file_types=[".txt", ".pdf", ".epub"])
        ingest = gr.Button("Index documents / فهرسة الملفات")
        ingest_status = gr.Textbox(label="Index status", lines=5)
        ingest.click(upload_knowledge, files, ingest_status)
    with gr.Tab("Media / الوسائط"):
        media_prompt = gr.Textbox(label="Prompt", lines=3)
        media_kind = gr.Radio(["image", "video"], value="image", label="Type")
        media_button = gr.Button("Send generation request")
        media_output = gr.Textbox(label="Provider response", lines=6)
        media_button.click(media_action, [media_prompt, media_kind], media_output)
    with gr.Tab("Owner / المالك"):
        gr.Markdown("Owner access is verified on the server. Set ADMIN_SECRET_CODE in deployment secrets.")
        owner_code = gr.Textbox(label="Owner code", type="password")
        login = gr.Button("Verify owner")
        login_status = gr.Textbox(label="Status")
        owner_ok = gr.State(False)
        login.click(owner_login, owner_code, [login_status, owner_ok])
        gr.Markdown("### Optional code runner\nEnable only in a private trusted deployment. It is not a hardened sandbox.")
        code_input = gr.Code(label="Python", language="python")
        run_button = gr.Button("Run snippet")
        code_output = gr.Textbox(label="Output", lines=6)
        run_button.click(code_action, [code_input, owner_ok], code_output)

if __name__ == "__main__":
    demo.launch(server_name=os.getenv("HOST", "127.0.0.1"),
                server_port=int(os.getenv("PORT", "7860")))
