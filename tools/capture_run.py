"""Capture actual CLI output in a PTY, then render the transcript to PNG.
Optional evidence generator: Pillow, DejaVu Sans Mono and a Unix PTY.
"""
from pathlib import Path
import errno, os, pty, select, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"screenshots"

def capture_cli():
    master, slave=pty.openpty()
    proc=subprocess.Popen([sys.executable,"cli.py"], cwd=ROOT, stdin=slave, stdout=slave, stderr=slave)
    os.close(slave)
    prompts=[("Социальный код сотрудника: ","EMP002"),("Название проекта: ","Цифровой кампус"),("Количество часов: ","120")]
    buf=bytearray()
    while True:
        readable,_,_=select.select([master],[],[],5)
        if not readable:
            if proc.poll() is not None: break
            raise TimeoutError("CLI did not respond")
        try: chunk=os.read(master,4096)
        except OSError as exc:
            if exc.errno==errno.EIO: break
            raise
        if not chunk: break
        buf.extend(chunk)
        if prompts and prompts[0][0].encode() in buf:
            _,answer=prompts.pop(0)
            os.write(master,(answer+"\n").encode())
    os.close(master)
    assert proc.wait()==0 and not prompts
    return "$ python cli.py\n"+buf.decode().replace("\r\n","\n")

def checked_commands(commands):
    lines=[]
    for command in commands:
        p=subprocess.run(command,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
        lines += ["$ "+" ".join(command).replace(sys.executable,"python"),p.stdout.rstrip(),f"[exit code: {p.returncode}]", ""]
    return "\n".join(lines)

def render(transcript,filename):
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",19)
    titlefont=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",20)
    lines=transcript.rstrip().splitlines()
    width=max(1100,int(max(font.getlength(line) for line in lines))+64)
    height=68+27*len(lines)+30
    im=Image.new("RGB",(width,height),"#101923"); draw=ImageDraw.Draw(im)
    draw.rectangle((0,0,width,46),fill="#203244")
    draw.text((22,10),"Терминал · зафиксированный фактический вывод",font=titlefont,fill="#dce9f5")
    for i,line in enumerate(lines):
        color="#8de0b0" if line.startswith(("$","[exit","OK","Успешно")) else "#e1eaf2"
        draw.text((30,61+i*27),line,fill=color,font=font)
    im.save(OUT/filename)

if __name__=="__main__":
    cli=capture_cli()
    checks=checked_commands([
        [sys.executable,"-m","compileall","-q","app.py","cli.py","src","generated","tools","tests"],
        [sys.executable,"-m","unittest","discover","-s","tests","-v"],
        [sys.executable,"tools/uml_tool.py","verify"],
        [sys.executable,"tools/render_sequence.py"],
    ])
    for data,stem in [(cli,"01-execution"),(checks,"02-verification")]:
        (OUT/(stem+".txt")).write_text(data,encoding="utf-8")
        render(data,stem+".png")
    print(cli)
    print(checks)
