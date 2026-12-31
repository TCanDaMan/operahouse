"""Read the printed vocal score (Rubinstein, Schott 1882) from the project's PDF.
python3 scan.py 88 out                  the whole of printed page 88 -> out/p088.png
python3 scan.py 88 out .03 .50          a view: left edge 3%, top edge 50% of the page; 45% wide, 25% high
python3 scan.py 88 out .03 .50 .30 .20  the same with your own width and height (smaller = larger notes)
Several views at once: python3 scan.py 88 out .03 .5 .45 .25  .32 .5 .45 .25  .53 .5 .45 .25"""
import sys, os, subprocess
PDF='/mnt/project-files/study-mode/scans/parsifaleinbhn00wage.pdf'; OFFSET=4   # printed page + 4 = page of the PDF; checked at pp. 2, 8, 56, 94, 117, 163, 202, 229, 261
def view(page,out,x=0,y=0,w=1,h=1):
    assert 2<=page<=261 and 0<=x<1 and 0<=y<1; os.makedirs(out,exist_ok=True); w=min(w,1-x); h=min(h,1-y)
    dpi=round(min(1400/(w*427/72),1400/(h*576/72))); W,H=427/72*dpi,8*dpi      # page is 427 x 576 points
    fn=f'{out}/p{page:03d}'+('' if (x,y,w,h)==(0,0,1,1) else f'_{round(x*100):02d}_{round(y*100):02d}'); p=str(page+OFFSET)
    subprocess.run(['pdftoppm','-png','-singlefile','-gray','-r',str(dpi),'-f',p,'-l',p,'-x',str(round(x*W)),'-y',str(round(y*H)),'-W',str(round(w*W)),'-H',str(round(h*H)),PDF,fn],check=True); print(fn+'.png')
if __name__=='__main__':
    page,out=int(sys.argv[1]),sys.argv[2]; a=[float(v) for v in sys.argv[3:]]
    if len(a)<=4: view(page,out,*a)
    else:
        assert len(a)%4==0,'four numbers for each view'
        for i in range(0,len(a),4): view(page,out,*a[i:i+4])
