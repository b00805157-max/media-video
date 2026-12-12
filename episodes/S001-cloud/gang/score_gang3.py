# 配乐 v2：长一点的欢快聊天 → 抢走刮停 → 心跳 → 变身低音炸＋黑帮律动 → 掏枪急停上膛 → 枪口推近重鼓 → 律动带走 → 片名出现时重低音收尾
import sys, subprocess, numpy as np, wave
SR=48000
B,C,D,K1,K3,K4,E=map(float,sys.argv[1:8])
M='../music/'
def load(f,ss,d):
    raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(ss),"-t",str(d),"-i",M+f,"-af","loudnorm=I=-16","-ar",str(SR),"-ac","1","-f","f32le","-"])
    return np.frombuffer(raw,np.float32).astype(float)
out=np.zeros(int(SR*(E+1)))
def add(sig,t,g=1.0,fi=0.02,fo=0.05):
    sig=sig.copy(); a=int(fi*SR); b=int(fo*SR)
    if a: sig[:a]*=np.linspace(0,1,a)
    if b: sig[-b:]*=np.linspace(1,0,b)
    i=int(t*SR); n=min(len(sig),len(out)-i); out[i:i+n]+=g*sig[:n]
tt=lambda d:np.arange(int(d*SR))/SR
add(load("Monkeys Spinning Monkeys.mp3",0,B+0.35),0,0.8,0.01,0.03)
n=tt(0.4); add(np.sin(2*np.pi*np.cumsum(np.linspace(1200,60,len(n)))/SR)*np.exp(-n*5)*0.6,B+0.3,0.9)
for k in range(3):
    for dt,g in ((0,1),(0.18,0.7)):
        n=tt(0.15); add(np.sin(2*np.pi*55*n)*np.exp(-n*25),C+0.15+k*0.55+dt,g)
n=tt(1.2); add(np.sin(2*np.pi*(45+40*np.exp(-n*6))*n)*np.exp(-n*2.5),D,1.0,0.003,0.2)
add(load("Hustle.mp3",8.0,K3-D+0.05),D,0.85,0.01,0.04)
# 进巷子：嗖
n=tt(0.35); add(np.random.randn(len(n))*np.sin(np.pi*n/0.35)*0.25,K1-0.1,1.0,0.0,0.05)
for dt,f in ((0.1,2500),(0.4,1800)):
    n=tt(0.06); add(np.random.randn(len(n))*np.exp(-n*80)*0.8+np.sin(2*np.pi*f*n)*np.exp(-n*60)*0.4,K3+dt,1.0,0.0,0.01)
# 枪口推近：重鼓
hit=K4
n=tt(1.2); add(np.sin(2*np.pi*(40+60*np.exp(-n*8))*n)*np.exp(-n*2.2)+np.random.randn(len(n))*np.exp(-n*20)*0.3,hit,1.0,0.002,0.3)
# 律动带走
add(load("Hustle.mp3",8.0+(K3-D)+0.05,E-hit-0.3),hit+0.25,0.85,0.05,0.6)
# 片名：低音炸
T=E-2.2
n=tt(1.8); add(np.sin(2*np.pi*(38+50*np.exp(-n*6))*n)*np.exp(-n*1.6),T,1.0,0.003,0.4)
out=out[:int(SR*E)]; out=out/max(1e-9,np.max(np.abs(out)))*0.85
w=wave.open('out3/score.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.repeat(out[:,None],2,1)*32767).astype(np.int16).tobytes()); w.close()
