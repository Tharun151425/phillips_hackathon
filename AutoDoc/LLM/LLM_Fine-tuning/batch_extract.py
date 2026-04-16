"""
Batch Dataset Extractor - Paste GitHub links and process them all
"""
import subprocess
import sys

# Paste your GitHub links here (one per line)
LINKS = """
https://github.com/lincity-ng/lincity-ng
https://github.com/geany/geany
https://github.com/coolyashas/VideoSys
https://github.com/servo/servo
https://github.com/actix/actix-web
https://github.com/BurntSushi/ripgrep
https://github.com/rwf2/Rocket
https://github.com/XAMPPRocky/tokei
https://github.com/bevyengine/bevy
https://github.com/tikv/tikv
https://github.com/denoland/deno
https://github.com/eza-community/eza
https://github.com/rust-lang/rust-analyzer
https://github.com/tokio-rs/mini-redis/
https://github.com/redpanda-data/connect
https://github.com/argoproj/argo-cd
https://github.com/milvus-io/milvus
https://github.com/jesseduffield/lazydocker
https://github.com/containers/podman
""".strip().split('\n')

# Filter empty lines
links = [link.strip() for link in LINKS if link.strip()]

print(f"\n🚀 Processing {len(links)} repositories...\n")
print("="*60)

for i, link in enumerate(links, 1):
    print(f"\n[{i}/{len(links)}] Processing: {link}")
    print("-"*60)
    
    result = subprocess.run(
        [sys.executable, "dataset_extractor.py", link],
        cwd="/Users/vishalbhat/RVCE/SEM 5/NLP/EL/AutoDoc/LLM/LLM_Fine-tuning"
    )
    
    if result.returncode != 0:
        print(f"⚠️ Failed: {link}")
    
    print("="*60)

print(f"\n✅ Done! Processed {len(links)} repos")
print("Run: python dataset_extractor.py --stats")
