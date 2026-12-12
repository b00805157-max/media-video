#!/bin/bash
# 黑帮版《No one can touch my Claude!》18 秒：Claude 图标精灵｜去平台角标（保留自加 AI 标识）｜慢动作｜黑帮定格名片
set -e
cd "$(dirname "$0")"
F=/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc
venc="-c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -an"
O=out; mkdir -p $O
SRC=clean.mp4
# 片段：名 起 止 速度（<1 为慢动作）
cut(){ local mi=""; [ "$5" = "mi" ] && mi=",minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:vsbmc=1,fps=24"
  ffmpeg -v error -y -ss $2 -to $3 -i $SRC -vf "setpts=PTS/$4$mi,scale=720:1280,setsar=1,fps=24$6" $venc $O/$1.mp4; }
LB=",drawbox=x=0:y=0:w=iw:h=110:color=black:t=fill,drawbox=x=0:y=ih-110:w=iw:h=110:color=black:t=fill"
cut A 0.00 1.375 0.9
cut B 1.375 2.58 0.85
cut C 2.58 3.58 0.6 mi
cut D 3.58 5.42 0.65 mi
cut E 5.42 6.46 0.6 mi
cut F1 6.46 7.13 0.32 mi "$LB"
# 定格：黑帮名片（慢推＋闪白）
ffmpeg -v error -y -ss 7.13 -i $SRC -frames:v 1 $O/frz.png
T="fontfile=$F:borderw=4:bordercolor=black"
ffmpeg -v error -y -loop 1 -framerate 24 -t 1.7 -i $O/frz.png -vf "zoompan=z='1+0.003*on':x='iw*0.62-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=720x1280:fps=24,eq=saturation=0.75:contrast=1.15,drawbox=x=0:y=0:w=iw:h=110:color=black:t=fill,drawbox=x=0:y=ih-110:w=iw:h=110:color=black:t=fill,fade=t=in:st=0:d=0.12:color=white,drawbox=x=0:y=ih-500:w=iw:h=300:color=black@0.5:t=fill,drawtext=$T:fontsize=58:fontcolor=white:x=(w-text_w)/2:y=h-480:text='白天：普通打工人':enable='gte(t,0.25)',drawtext=$T:borderw=6:fontsize=100:fontcolor=0xE53935:x=(w-text_w)/2:y=h-395:text='晚上：本区大佬':enable='gte(t,0.7)'" $venc -t 1.7 $O/FZ.mp4
cut F2 7.13 9.21 0.75 mi "$LB"
# 片尾标题：延长停留
ffmpeg -v error -y -ss 9.21 -i $SRC -vf "tpad=stop_mode=clone:stop_duration=1.5,scale=720:1280,setsar=1,fps=24,fade=t=out:st=2.0:d=0.4" -t 2.4 $venc $O/G.mp4
L="A B C D E F1 FZ F2 G"
: > $O/list.txt; for k in $L; do echo "file '$k.mp4'" >> $O/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/cat.mp4
st(){ python3 - $1 <<'PY'
import subprocess,sys
t=0
for k in "A B C D E F1 FZ F2 G".split():
    if k==sys.argv[1]: print(round(t,3)); break
    t+=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out/{k}.mp4"]))
PY
}
python3 score_gang.py $(st B) $(st C) $(st D) $(st F1) $(st FZ) $(st F2) $(st G) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $O/cat.mp4)
ffmpeg -v error -y -i $O/cat.mp4 -i $O/score.wav -map 0:v -map 1:a \
 -vf "drawtext=fontfile=$F:fontsize=22:fontcolor=white@0.85:x=w-text_w-24:y=h-50:text='AI生成 剧情纯属虚构'" \
 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5:LRA=11 -movflags +faststart ../final_gang_NoOneCanTouchMyClaude.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../final_gang_NoOneCanTouchMyClaude.mp4
