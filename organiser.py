import re 
import shutil
from pathlib import Path 

DEST=Path("/data/Doc_POET/")
'function to parse the ollama response into dict'
def parse_output(response:str)->dict:

    result=dict()
    
    title_match=re.search(r'TITLE:\s*(.+)',response)
    if(title_match): result['title']=title_match.group(1).strip()

    tag_match=re.search(r'TAG:\s*(.+)',response)
    if(tag_match): result['tag']=tag_match.group(1).strip()

    notes_match=re.search(r'SUMMARY:\s*(.*)',response,re.DOTALL)
    if(notes_match): result['notes']=notes_match.group(1).strip()

    return result


'To Orgaine the original and summary file in place with appropriate tag'
def organise(original_path:Path,response:str):
    parsed=parse_output(response)

    title=parsed['title']
    tag=parsed['tag']
    notes=parsed['notes']

    tag_dir=DEST/tag
    tag_dir.mkdir(parents=True,exist_ok=True)

    notes_path=tag_dir/"notes"/f'{title}.md'
    notes_path.parent.mkdir(parents=True,exist_ok=True)
    notes_path.write_text(f"#{title}\n\n\n{notes}")
    print(f"{title}.md saved in notes")

    dest_path=tag_dir/"originals"/original_path.name
    dest_path.parent.mkdir(parents=True,exist_ok=True)
    shutil.move(str(original_path),dest_path)
    print(f"{title}.md saved in notes")

if __name__ == "__main__":
    import sys
    from pathlib import Path

    if len(sys.argv) < 2:
        print("Usage: organizer.py <path_to_pdf>")
        sys.exit(1)

    # test with dummy response
    dummy = """TITLE: The Foundations of Quantum Computing
TAG: tech-articles
SUMMARY:
Origin: Quantum computing emerged from combining quantum mechanics and information theory.

QUIZ:
Q1: What two theories combined to create quantum computing?"""

    organise(Path(sys.argv[1]), dummy)

