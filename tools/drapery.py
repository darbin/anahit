"""Pose the fitted left hand and gather the hip wrap into it, in centimetres."""
import numpy as np
from sculpt import profile, smooth, unit

SHIFT = np.array([-7.7, -1.5, -11.5])
WRIST = np.array([44., 127., 32.4]) + SHIFT


def pose_arm(p, n):
    # Use the oblique forearm sections of right_hand.shape_left_arm. Every
    # point below the wrist follows the same translation as the held textile.
    axis = np.array([0., 1., -.542])
    h = p @ axis
    path = [[90, *SHIFT], [115, *SHIFT], [127, -5.6, -1.1, -9.5],
            [138, -2.31, -.62, -6.7], [146, -.81, -.38, -4.3],
            [160, 0, 0, -1.22], [174, 0, 0, 0], [182, 0, 0, 0]]
    p += profile(h, path).T
    # Inverse transpose of the displacement gradient. Preserve the fitted
    # finger normals, including the small nail and knuckle relief.
    mask = (h > 115) & (h < 174)
    u = h[mask]
    slope = (profile(u+.01, path) - profile(u-.01, path)).T / .02
    tilt = (n[mask] * slope).sum(1) / (1 + slope @ axis)
    n[mask] = unit(n[mask] - tilt[:, None] * axis)


def gather(p, scale):
    # The lower edge of the hip wrap turns forward into the pinch. Let the
    # pull die out towards the high waist, without flattening the ridges.
    width, height = round(319*scale), round(137*scale)+1
    waist = p[:width*height].reshape(height, width, 3)
    lower, _ = p[width*height:].reshape(2, -1, width, 3)
    angle = 2*np.pi*(np.arange(width)/width-.5)
    delta = profile(angle, [
        [.32, 0, 0, 0], [.46, 0, 0, 0], [.69, .33, -2.1, 1.06],
        [.89, .88, -5.4, 3.34], [1.06, 1.87, -8.1, 7.25],
        [1.22, 2.31, -9., 11.6], [1.34, 2.32, -9.2, 13.5],
        [1.56, 1.53, -7.68, 11.9], [1.85, .31, -3.1, 5.98],
        [2.21, 0, 0, 0], [2.42, 0, 0, 0]]).T
    v = np.linspace(0, 1, height)[:, None, None]
    waist += (1-smooth(v/.84))*delta
    # Move both sides of the rolled hem together.
    lower += (1-.44*np.linspace(0, 1, len(lower))[:, None, None])*delta


def hang(p, scale):
    # Keep the crease in the hand intact. Let the hanging pleats settle
    # against the hip and thigh, spreading again at the foot.
    x, y, z = p.copy().T
    p += profile(y, [
        [0, -.4, 0, 0], [11, -2.1, 0, .4], [36, -5.65, -.22, -.34],
        [65, -7., -.6, -3.4], [88, -8.3, -1.1, -6.4],
        [98, -8.64, -1.4, -8.62], [109, *SHIFT], [118, *SHIFT]]).T
    # The inner pleats turn back around the hip below the pinch.
    inside = smooth((44-x)/9)*smooth((34-z)/7)
    pull = smooth((112-y)/6.5)*smooth((y-65)/28)*inside
    p[:, 0] -= pull*3.3
    p[:, 0] += .55*smooth((38-x)/2.5)*smooth((y-105.7)/4.4)
    p[:, 2] -= pull*5.9
    p[:, 2] += 1.83*smooth((39-x)/4.9)*smooth((112-y)/5)*smooth((y-85)/16)
    p[:, 2] -= 1.55*smooth((37.8-x)/2.3)*smooth((y-107)/3.3)*smooth((116-y)/3.5)
    # Round the creases as they disappear into the fist. Include the
    # cap to keep the two copies of the rim coincident.
    w = round(198*scale)
    h = round(166*scale)+1
    end = (round(11*scale)+1)*w
    for part in (p[:w*h], p[-2*end:-end]):
        rings = part.reshape(-1, w, 3)
        strength = smooth((rings[:, :, 1:2]-99)/12)
        blur = rings.copy()
        for _ in range(round(9*scale**2)):
            blur += .24*(np.roll(blur,-1,axis=1)+np.roll(blur,1,axis=1)-2*blur)
        rings += strength*(blur-rings)


def fit_mantle(groups, scale):
    for name, p, n, f in groups:
        if name == 'Hand':
            pose_arm(p, n)
        elif name == 'Grip':
            p += SHIFT
        elif name in ('Mantle', 'Fall'):
            if name == 'Mantle':
                gather(p, scale)
            else:
                hang(p, scale)
            normal = np.cross(p[f[:,1]]-p[f[:,0]], p[f[:,2]]-p[f[:,0]])
            sums = np.zeros_like(n)
            for col in f.T:
                np.add.at(sums, col, normal)
            valid = np.linalg.norm(sums, axis=1) > 1e-12
            n[valid] = unit(sums[valid])
