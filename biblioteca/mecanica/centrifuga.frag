#version 330 compatibility
uniform vec3 view;
const float PI = 3.14159265359;
const float TAU = 6.28318530718;
const float SHUTTER = 0.0166667; // 180 deg a 30 fps

// Geometria parametrica de la bomba centrifuga (eje en Z, impulsor CCW)
const vec2  C       = vec2(0.0, 1.32);
const float R_EYE   = 0.25;
const float R_HUB   = 0.145;
const float R_IMP   = 0.68;
const float N_BLADE = 7.0;
const float TONGUE  = 0.62;       // angulo de la lengueta (rad), CCW desde +X
const float OMEGA   = 1.25663706; // TAU / 5.0 -> 3 revoluciones exactas en 15 s

float gT;

float hash12(vec2 p){
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p){
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash12(i);
    float b = hash12(i + vec2(1.0, 0.0));
    float c = hash12(i + vec2(0.0, 1.0));
    float d = hash12(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm2(vec2 p){
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 3; i++){
        v += a * vnoise(p);
        p = p * 2.03 + vec2(17.1, 31.7);
        a *= 0.5;
    }
    return v;
}

vec2 rot2(vec2 p, float a){
    float c = cos(a), s = sin(a);
    return vec2(c * p.x + s * p.y, -s * p.x + c * p.y);
}

float smin(float a, float b, float k){
    float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
    return mix(b, a, h) - k * h * (1.0 - h);
}

float sdBox3(vec3 p, vec3 b, float r){
    vec3 d = abs(p) - b + r;
    return min(max(d.x, max(d.y, d.z)), 0.0) + length(max(d, 0.0)) - r;
}

// Radio de la cavidad espiral de la voluta: estrecha tras la lengueta, crece CCW hacia la descarga
float voluteInnerR(float ang){
    float u = mod(ang - TONGUE, TAU) / TAU;
    return 0.725 + 0.345 * u;
}

// SDF 2D de la cavidad total: espiral de voluta + conducto de descarga tangencial arriba-derecha
float voluteCav2d(vec2 xy){
    vec2 q = xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);
    float rVol = voluteInnerR(ang);
    float dSpiral = (r - rVol) * 0.92;

    float dx = abs(xy.x - 0.875) - 0.215;
    float dyTop = xy.y - 2.52;
    float dyBot = 1.30 - xy.y;
    float dPipe = max(max(dx, dyTop), dyBot);

    return smin(dSpiral, dPipe, 0.075);
}

// SDF 2D del contorno exterior de la carcasa (voluta + difusor + 7 orejas de bulones)
float voluteExt2d(vec2 xy){
    vec2 q = xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);
    float rVol = voluteInnerR(ang) + 0.195;
    float dSpiral = (r - rVol) * 0.92;

    float dx = abs(xy.x - 0.875) - 0.345;
    float dyTop = xy.y - 2.52;
    float dyBot = 1.25 - xy.y;
    float dPipe = max(max(dx, dyTop), dyBot);

    float dBody = smin(dSpiral, dPipe, 0.09);

    for (int i = 0; i < 7; i++){
        float ba = TONGUE + 0.48 + float(i) * (TAU * 0.82 / 7.0);
        float br = voluteInnerR(ba) + 0.16;
        vec2 bp = C + vec2(cos(ba), sin(ba)) * br;
        dBody = smin(dBody, length(xy - bp) - 0.125, 0.045);
    }
    return dBody;
}

// Impulsor centrifugo 3D: disco trasero + 7 alabes curvados hacia atras + cono central
// rot2(p, +ang) rota el punto de consulta por -ang -> la pieza gira en +ang (CCW, igual que fluido y voluta)
float impeller3d(vec3 p, float ang){
    vec2 q = rot2(p.xy - C, +ang);
    float r = length(q);
    float a = atan(q.y, q.x);

    float disc = max(r - R_IMP, max(-0.245 - p.z, p.z + 0.145));
    disc = max(disc, (r - R_IMP + p.z + 0.145) * 0.7071 + 0.008);

    float k = TAU / N_BLADE;
    float rClamped = clamp(r, R_EYE, R_IMP);
    float sweep = -1.70 * (rClamped - R_EYE) - 0.35 * (rClamped - R_EYE) * (rClamped - R_EYE);
    float ai = mod(a - sweep + k * 0.5, k) - k * 0.5;
    float dArc = abs(ai) * r;
    float bladeHalf = mix(0.036, 0.025, (rClamped - R_EYE) / (R_IMP - R_EYE));
    float dBlade2d = dArc - bladeHalf;
    float dRad = max(R_EYE - 0.01 - r, r - R_IMP);
    dBlade2d = max(dBlade2d, dRad);
    dBlade2d *= 0.72;
    float dzBlade = max(-0.155 - p.z, p.z - 0.172);
    float dBlade = max(dBlade2d, dzBlade);
    dBlade = max(dBlade, (dBlade2d + p.z - 0.172) * 0.7071 + 0.006);

    float hubBase = max(r - R_HUB, max(-0.24 - p.z, p.z - 0.10));
    float nose = length(vec3(q, (p.z - 0.08) * 1.15)) - 0.115;
    float hub = smin(hubBase, nose, 0.03);

    return min(disc, min(dBlade, hub));
}

// Escena completa: vec2(distancia, materialID)
vec2 scene(vec3 p){
    float dBound = sdBox3(p - vec3(0.08, 1.38, 0.02), vec3(1.55, 1.50, 0.78), 0.0);
    if (dBound > 0.38) return vec2(min(p.y, dBound), 0.0);

    vec2 m = vec2(p.y, 0.0);
    float ang = OMEGA * gT;

    // 1. IMPULSOR CENTRIFUGO (ID 3)
    float dImp = impeller3d(p, ang);
    if (dImp < m.x) m = vec2(dImp, 3.0);

    // 2. TUERCA CENTRAL HEX/BRONCE + EJE TRASERO (ID 4)
    vec2 qr = rot2(p.xy - C, +ang);
    float nutR = length(qr);
    float nut = max(nutR - 0.058, abs(p.z - 0.185) - 0.032);
    float rearShaft = max(length(p.xy - C) - 0.125, max(-0.56 - p.z, p.z + 0.22));
    float dShaft = min(nut, rearShaft);
    if (dShaft < m.x) m = vec2(dShaft, 4.0);

    // 3. CARCASA VOLUTA EN CORTE CNC (ID 1 / ID 2)
    float ext2d = voluteExt2d(p.xy);
    float cav2d = voluteCav2d(p.xy);

    float body3d = max(ext2d, max(-0.44 - p.z, p.z - 0.255));
    body3d = max(body3d, (ext2d + p.z - 0.255) * 0.7071 + 0.012);
    body3d = max(body3d, (ext2d - p.z - 0.44) * 0.7071 + 0.016);

    float rPipe = length(vec2(p.x - 0.875, p.z));
    float pipeExt = max(rPipe - 0.30, max(1.85 - p.y, p.y - 2.52));
    float flange  = max(rPipe - 0.44, abs(p.y - 2.44) - 0.075);
    float topPort = smin(pipeExt, flange, 0.025);
    topPort = max(topPort, p.z - 0.175);
    float housing = smin(body3d, topPort, 0.03);

    float foot = sdBox3(p - vec3(0.05, 0.10, -0.10), vec3(0.95, 0.10, 0.36), 0.016);
    float neck = sdBox3(p - vec3(0.02, 0.32, -0.10), vec3(0.56, 0.20, 0.32), 0.02);
    housing = smin(housing, smin(foot, neck, 0.05), 0.045);

    float cavVol = max(cav2d, -0.265 - p.z);
    float cavTop = max(rPipe - 0.215, max(1.80 - p.y, p.y - 2.66));
    float cavCut = sdBox3(p - vec3(0.875, 2.24, 0.24), vec3(0.215, 0.42, 0.12), 0.015);
    float cavAll = min(cavVol, min(cavTop, cavCut));
    housing = max(housing, -cavAll);
    housing = max(housing, -(length(p.xy - C) - 0.135));

    float dBolts = 100.0;
    for (int i = 0; i < 7; i++){
        float ba = TONGUE + 0.48 + float(i) * (TAU * 0.82 / 7.0);
        float br = voluteInnerR(ba) + 0.16;
        vec2 bp = C + vec2(cos(ba), sin(ba)) * br;
        float hd = length(p.xy - bp);
        float hole = max(hd - 0.058, 0.22 - p.z);
        housing = max(housing, -hole);
        float bolt = max(hd - 0.048, abs(p.z - 0.236) - 0.016);
        bolt = max(bolt, -max(hd - 0.024, 0.240 - p.z));
        dBolts = min(dBolts, bolt);
    }

    vec2 footP = vec2(abs(p.x - 0.05) - 0.78, abs(p.z + 0.10) - 0.20);
    float fBolt = max(length(footP) - 0.050, abs(p.y - 0.218) - 0.030);
    dBolts = min(dBolts, fBolt);

    float oRingR = voluteInnerR(atan(p.y - C.y, p.x - C.x)) + 0.075;
    float oRingArc = abs(length(p.xy - C) - oRingR) - 0.014;
    float oRing = max(oRingArc, abs(p.z - 0.250) - 0.010);
    if (p.y > 1.72 && p.x > 0.50) oRing = 100.0;
    float dDark = min(dBolts, oRing);

    if (housing < m.x){
        bool isCut = (p.z > 0.244 && ext2d < 0.025) || (p.y > 1.90 && p.z > 0.165 && rPipe < 0.45);
        m = vec2(housing, isCut ? 2.0 : 1.0);
    }
    if (dDark < m.x) m = vec2(dDark, 7.0);

    // 4. FLUIDO EN CIRCULACION (ID 8)
    float zFront = mix(0.162, 0.140, smoothstep(1.85, 2.20, p.y));
    float flVol = max(cav2d + 0.004, -0.24 - p.z);
    float flPipe = max(rPipe - 0.210, max(1.80 - p.y, p.y - 2.51));
    float fl = smin(flVol, flPipe, 0.025);
    float zCut = p.z - zFront;
    fl = max(fl, zCut);
    fl = max(fl, (fl + zCut) * 0.7071 + 0.008);
    fl = max(fl, p.y - 2.51);
    fl = max(fl, -dImp + 0.003);
    fl = max(fl, -dShaft + 0.003);
    if (fl < m.x) m = vec2(fl, 8.0);

    return m;
}

vec3 normal(vec3 p){
    vec2 e = vec2(0.0005, 0.0);
    return normalize(vec3(
        scene(p + e.xyy).x - scene(p - e.xyy).x,
        scene(p + e.yxy).x - scene(p - e.yxy).x,
        scene(p + e.yyx).x - scene(p - e.yyx).x
    ));
}

vec3 studio(vec3 d){
    float hFade = smoothstep(0.0, 0.28, d.y);
    vec3 c = vec3(0.014, 0.019, 0.028) * hFade + vec3(0.065, 0.082, 0.112) * pow(max(0.0, d.y), 1.35);
    c += vec3(7.2, 7.6, 8.2) * smoothstep(0.76, 0.84, d.y) * (1.0 - smoothstep(0.28, 0.44, abs(d.x + 0.10)));
    c += vec3(4.2, 4.5, 5.0) * smoothstep(0.52, 0.80, d.z) * smoothstep(0.16, 0.52, d.y) * (1.0 - smoothstep(0.32, 0.60, abs(d.x)));
    c += vec3(3.6, 5.0, 7.2) * smoothstep(0.84, 0.94, -d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    c += vec3(7.0, 4.6, 2.4) * smoothstep(0.84, 0.94,  d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    c += vec3(2.2, 2.4, 2.8) * smoothstep(0.76, 0.92, d.z) * (1.0 - smoothstep(0.08, 0.28, abs(d.y - 0.14))) * hFade;
    c += vec3(0.95, 1.05, 1.20) * smoothstep(0.65, 0.95, d.z) * smoothstep(-0.08, 0.35, d.y);
    c += vec3(0.9, 1.0, 1.2) * smoothstep(0.68, 0.90, -d.z) * smoothstep(0.12, 0.50, d.y);
    return c;
}

float shadow(vec3 p, vec3 l){
    float t = 0.012, s = 1.0;
    for (int i = 0; i < 44; i++){
        float d = scene(p + t * l).x;
        s = min(s, 10.0 * d / t);
        if (s < 0.01 || t > 4.8) break;
        t += max(d, 0.008);
    }
    return clamp(s, 0.0, 1.0);
}

void fluidShading(vec3 p, vec3 vDir, vec3 lKey, inout vec3 n, out vec3 deepCol, out vec3 glowCol, out float specBoost){
    vec2 q = p.xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);

    float pRad = smoothstep(0.18, 0.88, r);
    float wDis = smoothstep(1.58, 1.95, p.y) * smoothstep(0.48, 0.72, p.x);
    float pPipe = smoothstep(1.65, 2.35, p.y);
    float press = clamp(mix(pRad, 0.82 + 0.18 * pPipe, wDis), 0.0, 1.0);

    vec3 deepBlue   = vec3(0.006, 0.16, 0.58);
    vec3 midCyan    = vec3(0.015, 0.46, 0.72);
    vec3 midAmber   = vec3(0.80,  0.38, 0.02);
    vec3 deepOrange = vec3(0.92,  0.18, 0.006);

    vec3 bodyCol;
    if (press < 0.42){
        bodyCol = mix(deepBlue, midCyan, press / 0.42);
    } else if (press < 0.65){
        bodyCol = mix(midCyan, midAmber, (press - 0.42) / 0.23);
    } else {
        bodyCol = mix(midAmber, deepOrange, (press - 0.65) / 0.35);
    }

    vec3 streakTint = mix(vec3(0.18, 0.84, 1.0), vec3(1.0, 0.70, 0.16), press);

    float spiralCoord = ang - 2.6 * r - OMEGA * gT * 1.15;
    vec2 sUV = vec2(spiralCoord * 3.8, r * 9.5 - gT * 2.4);
    float sf1 = fbm2(sUV);
    float sf2 = fbm2(sUV * 1.9 + vec2(3.1, -gT * 1.7));
    float stream = smoothstep(0.32, 0.76, 0.6 * sf1 + 0.4 * sf2);

    float wPipe = smoothstep(1.75, 2.08, p.y) * smoothstep(0.50, 0.75, p.x);
    float pf = fbm2(vec2((p.x - 0.875) * 14.0, p.y * 4.5 - gT * 3.1));
    stream = mix(stream, smoothstep(0.34, 0.78, pf), wPipe);

    n = normalize(n + vec3((sf1 - 0.5) * 0.08, (sf2 - 0.5) * 0.08, 0.0));

    vec3 hKey = normalize(lKey + vDir);
    vec3 hTop = normalize(normalize(vec3(0.3, 1.0, 0.8)) + vDir);
    specBoost = pow(max(dot(n, hKey), 0.0), 160.0) * 2.4 + pow(max(dot(n, hTop), 0.0), 80.0) * 1.05;

    deepCol = bodyCol * (0.72 + 0.48 * stream);
    glowCol = bodyCol * 0.24 + streakTint * (0.38 * stream);
}

vec3 trace(vec3 o, vec3 d, vec2 seed){
    vec3 col = vec3(0.0), weight = vec3(1.0);
    vec3 lKey = normalize(vec3(-2.4, 4.2, 3.4));

    for (int j = 0; j < 4; j++){
        float t = 0.0;
        vec2 hit = vec2(100.0, 0.0);
        for (int i = 0; i < 120; i++){
            hit = scene(o + t * d);
            if (hit.x < 0.00045 || t > 38.0) break;
            t += hit.x;
        }
        if (t > 38.0 || hit.x > 0.002){
            col += weight * studio(d) * (j == 0 ? 1.0 : 0.88);
            break;
        }

        vec3 p = o + d * t;
        vec3 n = normal(p);
        float ao = clamp(0.5 * scene(p + n * 0.08).x / 0.08 + 0.5 * scene(p + n * 0.28).x / 0.28, 0.0, 1.0);
        float light = max(dot(n, lKey), 0.0) * shadow(p + n * 0.0025, lKey);
        float grain = hash12(floor(p.xz * 650.0));

        if (hit.y < 0.5){
            vec2 off = p.xz;
            float fall = exp(-0.085 * dot(off, off));
            vec3 spill = vec3(0.015, 0.065, 0.16) * exp(-1.1 * dot(p.xz, p.xz))
                       + vec3(0.16, 0.048, 0.010) * exp(-1.2 * dot(p.xz - vec2(0.95, 0.10), p.xz - vec2(0.95, 0.10)));
            col += weight * (vec3(0.040, 0.046, 0.058) * (0.9 + 0.22 * grain) * (0.16 * ao + 0.56 * light) + spill * 0.42) * fall;
            float ndv = clamp(dot(n, -d), 0.0, 1.0);
            vec3 F = vec3(0.045) + vec3(0.955) * pow(1.0 - ndv, 5.0);
            weight *= F * (0.76 + 0.24 * ao) * fall;
            if (j == 3 || fall < 0.015) break;
            vec2 rr = vec2(hash12(seed + 19.0), hash12(seed + 23.0)) - 0.5;
            o = p + 0.0025 * n;
            d = normalize(reflect(d, n) + vec3(rr.x, rr.y, hash12(seed + 29.0) - 0.5) * 0.040);
            seed += 3.7;
            continue;
        }

        if (hit.y > 7.5){
            vec3 fDeep, fGlow;
            float specBoost;
            fluidShading(p, -d, lKey, n, fDeep, fGlow, specBoost);
            float ndv = clamp(dot(n, -d), 0.0, 1.0);
            vec3 F = vec3(0.065) + vec3(0.935) * pow(1.0 - ndv, 5.0);
            float depth = 0.38 + 0.62 * ao;
            col += weight * ((1.0 - F) * (fDeep * (0.28 * ao + 0.88 * light) * depth + fGlow * (0.68 + 0.32 * depth))
                 + vec3(0.95, 0.98, 1.0) * specBoost * (0.4 + 0.6 * ao));
            weight *= F * 0.95;
            vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
            o = p + 0.0025 * n;
            d = normalize(reflect(d, n) + 0.012 * vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0);
            seed += 3.7;
            continue;
        }

        vec3 F0 = vec3(0.65, 0.68, 0.72);
        float rough = 0.04;
        if (hit.y < 1.5){
            F0 = vec3(0.38, 0.43, 0.50);
            rough = 0.064;
            float mill = vnoise(p.xy * 65.0 + p.z * 25.0);
            F0 *= 0.92 + 0.12 * mill;
            n = normalize(n + vec3(mill - 0.5, vnoise(p.yz * 65.0) - 0.5, 0.0) * 0.012);
        } else if (hit.y < 2.5){
            F0 = vec3(0.76, 0.80, 0.86);
            rough = 0.028;
            float cnc = 0.5 + 0.5 * sin((p.x + p.y) * 115.0);
            F0 *= 0.95 + 0.08 * cnc;
            n = normalize(n + vec3(0.707, 0.707, 0.0) * 0.009 * (cnc - 0.5));
        } else if (hit.y < 3.5){
            F0 = vec3(0.86, 0.89, 0.94);
            rough = 0.022;
        } else if (hit.y < 4.5){
            F0 = vec3(0.92, 0.58, 0.20);
            rough = 0.048;
        } else {
            F0 = vec3(0.13, 0.15, 0.18);
            rough = 0.095;
        }

        float ndv = clamp(dot(n, -d), 0.0, 1.0);
        vec3 F = F0 + (vec3(1.0) - F0) * pow(1.0 - ndv, 5.0);
        col += weight * F0 * (0.024 * ao + 0.068 * light);
        weight *= F * (0.70 + 0.30 * ao);

        vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
        o = p + 0.0022 * n;
        d = normalize(reflect(d, n) + rough * vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0);
        seed += 3.7;
    }
    return col;
}

void main(){
    vec3 c = vec3(0.0);
    const int NS = 64;
    for (int i = 0; i < NS; i++){
        float fi = float(i);
        vec2 seed = gl_FragCoord.xy + fi * 29.3;
        gT = view.z + (hash12(seed + 3.0) - 0.5) * SHUTTER;

        float u = clamp(gT / 15.0, 0.0, 1.0);
        float s = 0.5 - 0.5 * cos(u * PI);
        float az = mix(-0.42, 0.42, s);
        float el = 0.18 + 0.07 * sin(s * PI);
        float dist = 6.30 - 0.45 * sin(s * PI);

        vec3 target = vec3(0.10, 1.32, 0.0);
        vec3 o = target + vec3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * dist;
        vec3 f = normalize(target - o);
        vec3 rgt = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
        vec3 up  = cross(rgt, f);

        vec2 lens = vec2(hash12(seed + 11.0), hash12(seed + 13.0)) - 0.5;
        o += (rgt * lens.x + up * lens.y) * 0.010;

        vec2 uv = (gl_FragCoord.xy + vec2(hash12(seed + 5.0), hash12(seed + 9.0)) - 0.5 - view.xy * 0.5) / view.y;
        c += trace(o, normalize(f * 1.85 + uv.x * rgt - uv.y * up), seed);
    }
    c /= float(NS);
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    gl_FragColor = vec4(pow(c, vec3(0.4545)), 1.0);
}
