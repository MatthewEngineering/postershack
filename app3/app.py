from dotenv import load_dotenv
load_dotenv()

import gradio as gr
from huggingface_hub import InferenceClient, whoami
import os

import limits
import storage
from gallery import load_gallery_with_meta, build_tab

client = InferenceClient(
    # provider="nscale",
    api_key=os.environ["HF_TOKEN"],
)

try:
    _hf_user = whoami(token=os.environ["HF_TOKEN"])["name"]
    HF_STATUS = f'<span style="color:green">&#10003; Connected as {_hf_user}</span>'
except Exception:
    HF_STATUS = '<span style="color:red">&#10007; HuggingFace connection failed</span>'


MAX_PROMPT = 1000


def generate_image(prompt: str, request: gr.Request):
    if not prompt.strip():
        return None
    if len(prompt) > MAX_PROMPT:
        raise gr.Error(f"Please keep the prompt under {MAX_PROMPT} characters.")
    if refused := limits.take(limits.visitor_ip(request)):
        raise gr.Error(refused)
    try:
        image = client.text_to_image(prompt, model="black-forest-labs/FLUX.1-schnell")
    except Exception as e:
        print(f"generation failed: {e}", flush=True)
        raise gr.Error("Hugging Face couldn't generate the image. Please try again later.")
    storage.save(image, prompt)
    return image


# with gr.Blocks(title="Postershack — Image Generator", theme=gr.themes.Soft(), css="footer { display: none !important; }") as demo:
# delete_cache: every hour, drop Gradio's temporary copies older than a day.
with gr.Blocks(title="Postershack — Image Generator", delete_cache=(3600, 86400)) as demo:

    gr.Markdown("# Postershack Image Generator")

    with gr.Tabs():

        gallery, gallery_meta = build_tab()

        with gr.TabItem("Generate"):
            gr.Markdown(
                "Designed using FLUX.1-schnell via HuggingFace Inference &nbsp;|&nbsp; "
                "[Model](https://huggingface.co/black-forest-labs/FLUX.1-schnell)"
                f" &nbsp;|&nbsp; {HF_STATUS}"
            )
            with gr.Row():
                with gr.Column(scale=1):
                    prompt = gr.Textbox(
                        label="Prompt",
                        placeholder="Describe the image you want to generate…",
                        lines=4,
                    )
                    generate_btn = gr.Button("Generate", variant="primary")
                with gr.Column(scale=1):
                    output = gr.Image(label="Generated Image", type="pil")

            EXAMPLES = [
                ["Misty Forest",     "A misty forest at dawn with golden light filtering through ancient trees"],
                ["Moon Portrait",    "A cinematic portrait of an astronaut on the moon, Earth reflected in the visor"],
                ["Cyber City",       "A futuristic city skyline at night, neon reflections on wet streets"],
                ["Mountain Dragon",  "A dragon perched on a snow-capped mountain peak, wings spread wide"],
                ["Aurora Lake",      "Swirling aurora borealis over a frozen Scandinavian lake, long exposure"],
                ["Artisan Table",    "A rustic wooden table with artisan bread, olive oil, and fresh herbs, studio lighting"],
                ["Venice Canal",     "An oil painting of a Venice canal at sunset, gondolas reflected in golden water"],
                ["Dewdrop Web",      "A macro photograph of a dewdrop on a spider web, rainbow refraction"],
                ["Storm Lighthouse", "A lone lighthouse on a rocky cliff during a stormy night, dramatic waves"],
                ["Zen Garden",       "A Japanese zen garden with raked sand, mossy stones, and cherry blossoms"],
                ["Lost Library",     "An abandoned library with sunbeams cutting through dusty air, books piled high"],
                ["Steampunk Ship",   "A steampunk airship floating above a Victorian city, brass gears and exhaust"],
                ["Moonlit Wolf",     "A wolf howling at a full moon over a snow-covered pine forest, blue hour"],
                ["Coral Reef",       "An underwater coral reef teeming with tropical fish, crystal clear turquoise water"],
                ["Blacksmith Forge", "A medieval blacksmith's forge, glowing embers, sparks flying, dramatic shadows"],
                ["Old Fisherman",    "A photorealistic portrait of an elderly fisherman with weathered skin and kind eyes"],
                ["Nordic Interior",  "A minimalist Scandinavian living room, white walls, warm wood, morning light"],
                ["Tokyo Alley",      "A cyberpunk street market in a rainy Tokyo alley, neon signs, food stalls"],
                ["Lavender Fields",  "A field of lavender in Provence at golden hour, a farmhouse in the distance"],
                ["Spice Mandala",    "An intricate mandala made of colorful spices and flowers, flat lay, overhead"],
                ["Star Trails",      "A time-lapse composite of star trails above the Sahara desert, sand dunes silhouette"],
                ["Reading Nook",     "A cozy reading nook by a rain-streaked window, candle, cup of tea, autumn outside"],
                ["Diving Eagle",     "A hyperrealistic eagle in mid-dive, feathers sharp, mountain valley below"],
                ["Mars Greenhouse",  "A futuristic greenhouse on Mars, lush green plants inside, red barren landscape outside"],
                ["Melting Clocks",   "A surreal painting of a giant clock melting over a desert canyon, Dalí style"],
                ["Lion Portrait",    "A close-up of a lion's face, golden hour backlight, mane blowing in the wind"],
                ["Tea Ceremony",     "A traditional Japanese tea ceremony, cherry blossoms falling through a paper screen"],
                ["Retro Diner",      "A neon-lit 1980s American diner at night, rain on the pavement, retro cars"],
                ["Roman Colosseum",  "An ancient Roman colosseum at dusk, moody storm clouds, dramatic lighting"],
                ["Bioluminescence",  "A bioluminescent beach at night, glowing blue waves lapping white sand"],
                ["Balloon Festival", "A hot air balloon festival at sunrise, dozens of colorful balloons over green hills"],
                ["Glowing Forest",   "A dark forest path with glowing mushrooms and fireflies, fantasy mood"],
            ]

            title_col = gr.Textbox() # visible=False)
            gr.Markdown("### Example prompts")
            gr.Examples(examples=EXAMPLES, inputs=[title_col, prompt])

            generate_btn.click(fn=generate_image, inputs=prompt, outputs=output)
            prompt.submit(fn=generate_image, inputs=prompt, outputs=output)


        with gr.TabItem("Settings"):
            gr.Markdown(
                "## Billing\n"
                "[View HuggingFace Billing](https://huggingface.co/settings/billing)"
            )

    demo.load(fn=load_gallery_with_meta, outputs=[gallery, gallery_meta])

if __name__ == "__main__":
    # The gallery serves its images straight from this folder; nothing else in DATA_DIR is served.
    demo.launch(allowed_paths=[str(storage.IMAGES_DIR)])
