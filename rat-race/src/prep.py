"""RAT RACE prep: the Gemini stills (1438x2576) to the film's 1080x1920, all cut the same way.
master  = the picked still (belt in front); nobelt = the same without the belt; plate = nobelt with the wheel empty;
smile / devil_panic = nobelt with one face changed each. Measured: outside the edited zone they differ by JPEG noise."""
import cv2, os
from paths import FILM, build
def prep(name):
    im = cv2.imread(os.path.join(FILM, 'sources', name + '.jpg'))
    return cv2.resize(im, (1080, 1935), interpolation=cv2.INTER_AREA)[7:1927]
if __name__ == '__main__':
    for n in ('master', 'nobelt', 'plate', 'smile', 'devil_panic'):
        cv2.imwrite(build(n + '.png'), prep(n))
