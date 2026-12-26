"""mist, glow and grain on every frame (post.go), then one mp4 per layout"""
import sys,glob,os,subprocess;import post
lay,W,H=sys.argv[1],sys.argv[2],sys.argv[3];os.makedirs('done',exist_ok=True);n=0
for f in sorted(glob.glob(f'fr/{lay}_[0-9][0-9][0-9][0-9].png')):
    i=f[-8:-4];os.replace(f,f'fr/{lay}{i}_x_night.png');m=f'fr/{lay}_{i}_mask.png';os.replace(m,f'fr/{lay}{i}_x_mask.png');post.go(f'fr/{lay}{i}','x','night').save(f'done/{lay}_{n:04d}.png');n+=1
print(lay,n,'frames',flush=True);os.makedirs('out',exist_ok=True)
subprocess.run(f'ffmpeg -y -loglevel error -framerate 24 -i done/{lay}_%04d.png -vf "scale={W}:{H}:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryslow -crf 21 -profile:v high -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/open_{lay}.mp4',shell=True,check=True)
