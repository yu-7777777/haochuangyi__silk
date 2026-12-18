import imageio_ffmpeg as ff,cv2,subprocess
p='work/fix8-07.mp4'
v=cv2.VideoCapture(p)
print(v.get(5),v.get(7));v.release()
subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-i',p,'-vf','settb=AVTB,setpts=N*1000000/24,tpad=stop_mode=clone:stop=4,fps=24','-frames:v','156','-c:v','libx264','-threads','4','-preset','veryfast','-crf','13','-video_track_timescale','24000','work/joined-07.mp4'],check=True)
v=cv2.VideoCapture('work/joined-07.mp4');print(v.get(5),v.get(7));assert v.get(7)==156
