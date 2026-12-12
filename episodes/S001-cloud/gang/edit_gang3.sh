#!/bin/bash
# 黑帮版 v2：开头加长聊天｜无字幕｜片名压在最后画面：Claude 图标精灵｜去平台角标（保留自加 AI 标识）｜慢动作｜黑帮定格名片
set -e
cd "$(dirname "$0")"
F=/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc
venc="-c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -an"
O=out3; mkdir -p $O
SRC=clean.mp4
# 片段：名 起 止 速度（<1 为慢动作）
cut(){ local mi=""; [ "$5" = "mi" ] && mi=",minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:vsbmc=1,fps=24"
  ffmpeg -v error -y -ss $2 -to $3 -i $SRC -vf "setpts=PTS/$4$mi,scale=720:1280,setsar=1,fps=24$6" $venc $O/$1.mp4; }
LB=",drawbox=x=0:y=0:w=iw:h=110:color=black:t=fill,drawbox=x=0:y=ih-110:w=iw:h=110:color=black:t=fill"
# 开头：和 Claude 聊得正开心（办公室 → 聊天屏幕 → 办公室）
cut A1 0.00 0.75 0.7 mi
python3 ../build/chat_montage.py >/dev/null 2>&1 || (cd .. && python3 build/chat_montage.py)
ffmpeg -v error -y -loop 1 -framerate 24 -t 0.8 -i ../build/chat1.png -loop 1 -framerate 24 -t 1.0 -i ../build/chat2.png -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,setsar=1,fps=24" $venc $O/CH.mp4
cut A2 0.75 1.375 0.7 mi
cut B 1.375 2.58 0.85
cut C 2.58 3.44 0.6 mi
cut D 3.58 5.42 0.65 mi
cut E 5.60 6.46 0.55 mi
# 巷子对峙（飒版）：变速＋多机位推近＋闪白震屏，统一电影调色
GR=",eq=contrast=1.12:saturation=1.15,vignette=PI/5"
cz(){ echo ",crop=iw/$1:ih/$1:iw*$2-iw/$1/2:ih*$3-ih/$1/2,scale=720:1280"; }
cut K1 6.46 6.70 1.0 "" "$GR$LB"
cut K2 6.70 6.95 0.5 mi "$(cz 2.2 0.63 0.28)$GR$LB"
cut K3 6.95 7.15 0.3 mi "$(cz 1.7 0.60 0.27)$GR$LB"
cut K4 7.15 7.35 0.25 mi ",crop=iw/1.08:ih/1.08:(iw-iw/1.08)/2+14*sin(t*55)*exp(-3*t):(ih-ih/1.08)/2+10*cos(t*47)*exp(-3*t),scale=720:1280,fade=t=in:st=0:d=0.12:color=white$GR$LB"
cut K5 7.35 7.75 0.6 mi "$(cz 1.6 0.52 0.45)$GR$LB"
cut F2 7.90 9.21 0.6 mi "$GR$LB"
ffmpeg -v error -y -sseof -0.05 -i $O/F2.mp4 -frames:v 1 $O/last.png
ffmpeg -v error -y -loop 1 -framerate 24 -t 1.0 -i $O/last.png -vf "zoompan=z='1+0.002*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=720x1280:fps=24,setsar=1" $venc $O/F3.mp4
ffmpeg -v error -y -f concat -safe 0 -i <(printf "file '$PWD/$O/F2.mp4'\nfile '$PWD/$O/F3.mp4'\n") -c copy $O/F23.mp4
D23=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $O/F23.mp4)
TS=$(python3 -c "print($D23-2.2)")
ffmpeg -v error -y -i $O/F23.mp4 -loop 1 -i title.png -filter_complex "[1:v]format=rgba,fade=t=in:st=$TS:d=0.5:alpha=1[t];[0:v][t]overlay=0:H*0.66:shortest=1,fade=t=out:st=$(python3 -c "print($D23-0.35)"):d=0.35" $venc $O/FE.mp4
L="A1 CH A2 B C D E K1 K2 K3 K4 K5 FE"
: > $O/list.txt; for k in $L; do echo "file '$k.mp4'" >> $O/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/cat.mp4
st(){ python3 - $1 <<'PY'
import subprocess,sys
t=0
for k in "A1 CH A2 B C D E K1 K2 K3 K4 K5 FE".split():
    if k==sys.argv[1]: print(round(t,3)); break
    t+=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out3/{k}.mp4"]))
PY
}
python3 score_gang3.py $(st B) $(st C) $(st D) $(st K1) $(st K3) $(st K4) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $O/cat.mp4)
ffmpeg -v error -y -i $O/cat.mp4 -i $O/score.wav -map 0:v -map 1:a \
 -vf "drawtext=fontfile=$F:fontsize=22:fontcolor=white@0.85:x=w-text_w-24:y=h-50:text='AI生成 剧情纯属虚构'" \
 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5:LRA=11 -movflags +faststart ../final_gang_v3_NoOneCanTouchMyClaude.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../final_gang_v3_NoOneCanTouchMyClaude.mp4
