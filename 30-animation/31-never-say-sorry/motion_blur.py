"""motion_blur.py <first> <last> : half-shutter motion blur for one fast camera move, final/ -> blur/ (frames first..last, same shot)."""
import subprocess, sys
a, b = map(int, sys.argv[1:3]); n = b-a+1
# 8 in-between images per frame; average the 5 centred on each frame
vf = "tpad=start_mode=clone:start=1:stop_mode=clone:stop=2,minterpolate=fps=240:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=umh:search_param=64:vsbmc=0:scd=none,tmix=frames=5,select='gte(n\\,10)*not(mod(n-10\\,8))'"
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-start_number',str(a),'-i','final/%05d.png','-frames:v',str(n),'-vf',"trim=end_frame=%d,setpts=PTS-STARTPTS,"%n+vf,'-fps_mode','passthrough','-start_number',str(a),'blur/%05d.png'], check=True)
