import os

import gradio as gr
from PIL import Image

import storage

# Off unless set to "true": on the public site anyone could use them.
ALLOW_UPLOAD = os.environ.get("ALLOW_UPLOAD") == "true"
ALLOW_DELETE = os.environ.get("ALLOW_DELETE") == "true"


def load_gallery_with_meta() -> tuple:
    records = [r for r in storage.load()[:20] if storage.image_path(r["file"]).exists()]
    return [(str(storage.image_path(r["file"])), r["prompt"]) for r in records], records


def _on_select(evt: gr.SelectData, meta: list):
    if meta and evt.index < len(meta):
        fname = meta[evt.index]["file"]
        return gr.update(visible=True), fname, f"**Selected:** `{fname}`"
    return gr.update(visible=False), "", ""


def _delete(filename: str):
    if filename:
        storage.delete(filename)
    images, meta = load_gallery_with_meta()
    return images, meta, gr.update(visible=False), "", "", gr.update(visible=False)


def _download(filename: str):
    if not filename or not storage.image_path(filename).exists():
        return gr.update(visible=False)
    return gr.update(value=str(storage.image_path(filename)), visible=True)


def _upload(filepath):
    if filepath is None:
        return load_gallery_with_meta()
    img = Image.open(filepath)
    storage.save(img, "Uploaded image")
    return load_gallery_with_meta()


def build_tab() -> tuple:
    """Build the Gallery tab UI. Returns (gallery, gallery_meta) for use in demo.load."""
    with gr.TabItem("Gallery"):
        gallery_meta = gr.State([])
        selected_file = gr.State("")

        with gr.Row():
            refresh_btn = gr.Button("Refresh", variant="secondary")
            if ALLOW_UPLOAD:
                upload_btn = gr.UploadButton("Upload Image", file_types=["image"], variant="secondary")

        gallery = gr.Gallery(
            label="Previously generated images",
            columns=3,
            object_fit="cover",
            height="auto",
        )

        with gr.Row(visible=False) as action_bar:
            selected_label = gr.Markdown("")
            download_btn = gr.Button("Download", variant="secondary", size="sm")
            if ALLOW_DELETE:
                delete_btn = gr.Button("Delete", variant="stop", size="sm")

        download_file = gr.File(label="Download", visible=False, interactive=False)

        refresh_btn.click(fn=load_gallery_with_meta, inputs=[], outputs=[gallery, gallery_meta])

        gallery.select(
            fn=_on_select,
            inputs=[gallery_meta],
            outputs=[action_bar, selected_file, selected_label],
        )

        if ALLOW_DELETE:
            delete_btn.click(
                fn=_delete,
                inputs=[selected_file],
                outputs=[gallery, gallery_meta, action_bar, selected_file, selected_label, download_file],
            )

        download_btn.click(fn=_download, inputs=[selected_file], outputs=[download_file])

        if ALLOW_UPLOAD:
            upload_btn.upload(fn=_upload, inputs=[upload_btn], outputs=[gallery, gallery_meta])

    return gallery, gallery_meta
