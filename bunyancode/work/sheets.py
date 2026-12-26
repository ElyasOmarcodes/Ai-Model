"""Preview sheets: launch/preview-carousel.jpg and social/preview-sheet.jpg. Run in bunyancode/."""
import cv2, numpy as np, glob
L=sorted(glob.glob("launch/output/jpg/[01]*.jpg")); t=[cv2.resize(cv2.imread(f),(568,710),interpolation=cv2.INTER_AREA) for f in L]
t.append(np.full_like(t[0],235))
cv2.imwrite("launch/preview-carousel.jpg",np.vstack([np.hstack(t[:6]),np.hstack(t[6:12])]),[cv2.IMWRITE_JPEG_QUALITY,88])
def fit(f,w): a=cv2.imread(f"social/png/{f}.png"); return cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
pad=lambda a: np.pad(a,((12,12),(12,12),(0,0)),constant_values=205)
rows=[]
for pair in (["facebook-cover","x-header"],["youtube-banner","website-hero"],["website-og-image","website-services"],["linkedin-personal-cover","linkedin-company-cover"]):
    im=[fit(n,1176) for n in pair]; h=max(i.shape[0] for i in im); rows.append(np.hstack([pad(np.pad(i,((0,h-i.shape[0]),(0,0),(0,0)),constant_values=205)) for i in im]))
rows.append(np.hstack([pad(fit(n,456)) for n in ["profile-navy","profile-light","profile-green","instagram-post-intro","instagram-post-services"]])[:, :2400])
car=[f"carousel-0{i}-"+k for i,k in enumerate(["cover","software","web","mobile","network","security","ai","cloud","support"])]
rows.append(np.hstack([pad(cv2.resize(cv2.imread(f"social/png/{c}.png"),(242,302))) for c in car])[:, :2400])
W=max(r.shape[1] for r in rows); out=np.vstack([np.pad(r,((0,0),(0,W-r.shape[1]),(0,0)),constant_values=205) for r in rows])
cv2.imwrite("social/preview-sheet.jpg",out,[cv2.IMWRITE_JPEG_QUALITY,86])
