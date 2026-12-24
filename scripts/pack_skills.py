"""Package a fixed allowlist so private state cannot enter skill archives."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
APPS = "youtube shows whatsapp nextcloud immich messages byd wallet".split()
EXTRA = {
    "nextcloud": ["scripts/check_export.py", "references/services.md"],
    "immich": ["references/services.md"],
    "shows": ["scripts/shows.py", "docs/setup-shows.md", "docs/images/shows-plex-1-type.png",
              "docs/images/shows-plex-2-folder.png", "docs/images/shows-plex-3-agent.png"],
    "whatsapp": ["references/whatsapp.md", "scripts/whatsapp_snapshot.py", "scripts/whatsapp_reader.py"],
}


def build(output):
    output.mkdir(exist_ok=True, parents=True)
    def read(path):
        return (ROOT/path).read_text(encoding="utf-8")
    def package(name, files, generated):
        with ZipFile(output/(name+".zip"), "w", ZIP_DEFLATED) as z:
            for path in files:
                z.writestr(name+"/"+path, (ROOT/path).read_bytes())
            for path, body in generated.items():
                z.writestr(name+"/"+path, body)
    common = ['SKILL.md', 'agents/openai.yaml', 'references/migrations.md', 'references/operations.md',
              'references/privacy.md', 'references/samsung.csv', 'references/google.csv',
              'references/oppo.csv', 'references/alternatives.csv', 'scripts/phone.py',
              'scripts/score.py', 'docs/start-here.md', 'docs/setup-computer.md',
              'docs/setup-phone.md', 'docs/troubleshooting.md']
    common += [f'references/apps/{name}.md' for name in APPS+['scope']]
    package('degoogle-phone',list(dict.fromkeys(common+sum(EXTRA.values(),[]))),{})
    for app in APPS:
        name = 'degoogle-'+app
        content = read('references/apps/'+app+'.md').replace('](../../','](').replace('](../','](references/')
        title, desc, _ = content.split('\n\n',2)
        title = title[2:]
        skill = f'---\nname: {name}\ndescription: {json.dumps(desc)}\n---\n\n'+content+'\n'+read('references/apps/scope.md')
        fields = dict(display_name=title, short_description="Review "+title+" on Android",
                      default_prompt=f"Use ${name} for a read-only review of {title}. Preserve existing services.")
        yaml = 'interface:\n'+''.join(f'  {k}: {json.dumps(v)}\n' for k,v in fields.items())
        package(name,EXTRA.get(app,[]),{'SKILL.md':skill,'agents/openai.yaml':yaml})


if __name__ == "__main__":
    build(ROOT/'dist')
