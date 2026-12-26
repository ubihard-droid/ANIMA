#version 330 compatibility
uniform vec3 view;
const float PI = 3.14159265359;
const float TAU = 6.28318530718;
const float SHUTTER = 0.0166667; // 180 deg a 30 fps

// Geometria parametrica del ventilador centrifugo tipo turbina (rodete Sirocco / jaula de ardilla profunda)
const vec2  C        = vec2(0.0, 1.32);
const float R_INNER  = 0.55;  // cavidad interior amplia y hueca
const float R_OUTER  = 0.67;  // corona de paletas finas
const float Z_BACK   = -0.46; // tambor profundo
const float Z_FRONT  =  0.22; // frente abierto
const float N_BLADE  = 36.0;  // 36 paletas finas curvadas tipo Sirocco
const float TONGUE   = 0.56;  // lengueta (rad), caracol crece CCW hacia descarga superior-derecha
const float OMEGA    = 1.25663706; // TAU / 5.0 -> 3 revoluciones exactas en 15 s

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

float sdCapsule(vec3 p, vec3 a, vec3 b, float r){
    vec3 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h) - r;
}

float scrollInnerR(float ang){
    float u = mod(ang - TONGUE, TAU) / TAU;
    return 0.74 + 0.36 * u;
}

float scrollCav2d(vec2 xy){
    vec2 q = xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);
    float dSpiral = (r - scrollInnerR(ang)) * 0.90;

    float dx = abs(xy.x - 0.89) - 0.25;
    float dyTop = xy.y - 2.48;
    float dyBot = 1.28 - xy.y;
    float dDuct = max(max(dx, dyTop), dyBot);
    return smin(dSpiral, dDuct, 0.065);
}

float scrollExt2d(vec2 xy){
    vec2 q = xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);
    float dSpiral = (r - (scrollInnerR(ang) + 0.145)) * 0.90;

    float dx = abs(xy.x - 0.89) - 0.35;
    float dyTop = xy.y - 2.48;
    float dyBot = 1.24 - xy.y;
    float dDuct = max(max(dx, dyTop), dyBot);
    return smin(dSpiral, dDuct, 0.075);
}

// Rodete Sirocco tipo jaula de ardilla fiel a la foto real (rot2(p, +ang) -> giro CCW)
vec2 siroccoRotor(vec3 p, float ang){
    vec2 q = rot2(p.xy - C, +ang);
    float r = length(q);
    float a = atan(q.y, q.x);

    float backDisc = max(r - (R_OUTER + 0.006), abs(p.z - Z_BACK) - 0.022);
    float ringRad  = max(R_INNER - 0.014 - r, r - (R_OUTER + 0.010));
    float frontRing = max(ringRad, abs(p.z - Z_FRONT) - 0.014);
    float dShell = min(backDisc, frontRing);

    float k = TAU / N_BLADE;
    float rC = clamp(r, R_INNER, R_OUTER);
    float u = (rC - R_INNER) / (R_OUTER - R_INNER);
    float sweep = 0.16 * u + 0.24 * u * u;
    float ai = mod(a - sweep + k * 0.5, k) - k * 0.5;
    float dArc = abs(ai) * r - 0.009;
    float dRad = max(R_INNER - r, r - R_OUTER);
    float dzBlade = max(Z_BACK - p.z, p.z - Z_FRONT);
    float dBlades = max(max(dArc, dRad) * 0.72, dzBlade);

    float hubOut = max(r - 0.175, max(Z_BACK - 0.02 - p.z, p.z - (Z_BACK + 0.145)));
    float hubBore = 0.088 - r;
    float keyway = sdBox3(vec3(q.x, q.y - 0.088, p.z - (Z_BACK + 0.055)), vec3(0.020, 0.024, 0.11), 0.002);
    float hub = max(hubOut, max(hubBore, -keyway));

    float flange = max(r - 0.255, max(Z_BACK - p.z, p.z - (Z_BACK + 0.040)));
    dShell = min(dShell, flange);

    float kb = TAU / 10.0;
    float ab = mod(a + kb * 0.5, kb) - kb * 0.5;
    vec2 qb = vec2(r * cos(ab) - 0.215, r * sin(ab));
    float dHubBolts = max(length(qb) - 0.014, abs(p.z - (Z_BACK + 0.046)) - 0.010);

    float kr = TAU / 3.0;
    float ar = mod(a + kr * 0.5, kr) - kr * 0.5;
    vec3 pr = vec3(r * cos(ar), r * sin(ar), p.z);
    float dRods = sdCapsule(pr, vec3(0.165, 0.0, Z_BACK + 0.095), vec3(R_INNER + 0.008, 0.0, Z_FRONT - 0.015), 0.011);
    float dAnchor1 = length(pr - vec3(0.168, 0.0, Z_BACK + 0.095)) - 0.022;
    float dAnchor2 = length(pr - vec3(R_INNER + 0.008, 0.0, Z_FRONT - 0.015)) - 0.020;

    float dBright = min(min(hub, dHubBolts), min(dRods, min(dAnchor1, dAnchor2)));

    vec2 res = vec2(dShell, 3.5);
    if (dBlades < res.x) res = vec2(dBlades, 3.0);
    if (dBright < res.x) res = vec2(dBright, 4.0);
    return res;
}

vec2 scene(vec3 p){
    float dBound = sdBox3(p - vec3(0.08, 1.38, -0.10), vec3(1.65, 1.52, 0.96), 0.0);
    if (dBound > 0.38) return vec2(min(p.y, dBound), 0.0);

    vec2 m = vec2(p.y, 0.0);
    float ang = OMEGA * gT;

    vec2 rot = siroccoRotor(p, ang);
    if (rot.x < m.x) m = rot;

    float ext2d = scrollExt2d(p.xy);
    float cav2d = scrollCav2d(p.xy);

    float body3d = max(ext2d, max(-0.56 - p.z, p.z - 0.25));
    body3d = max(body3d, (ext2d + p.z - 0.25) * 0.7071 + 0.010);
    body3d = max(body3d, (ext2d - p.z - 0.56) * 0.7071 + 0.015);

    float flange = sdBox3(p - vec3(0.89, 2.42, -0.15), vec3(0.42, 0.06, 0.44), 0.010);
    flange = max(flange, p.z - 0.25);
    float housing = smin(body3d, flange, 0.02);

    float foot = sdBox3(p - vec3(0.06, 0.10, -0.14), vec3(1.00, 0.10, 0.48), 0.016);
    float neck = sdBox3(p - vec3(0.02, 0.30, -0.14), vec3(0.58, 0.18, 0.44), 0.02);
    housing = smin(housing, smin(foot, neck, 0.05), 0.045);

    float cavVol = max(cav2d, -0.495 - p.z);
    housing = max(housing, -cavVol);
    housing = max(housing, -(length(p.xy - C) - 0.088));

    float dBolts = 100.0;
    vec2 footP = vec2(abs(p.x - 0.06) - 0.82, abs(p.z + 0.14) - 0.30);
    dBolts = min(dBolts, max(length(footP) - 0.048, abs(p.y - 0.218) - 0.030));
    for (int i = -1; i <= 1; i++){
        vec2 fb = vec2(0.89 + float(i) * 0.32, -0.28);
        dBolts = min(dBolts, max(length(vec2(p.x - fb.x, p.z - fb.y)) - 0.035, abs(p.y - 2.495) - 0.020));
    }

    if (housing < m.x){
        bool isCut = (p.z > 0.238 && ext2d < 0.025);
        m = vec2(housing, isCut ? 2.0 : 1.0);
    }
    if (dBolts < m.x) m = vec2(dBolts, 7.0);

    // Flujo de aire presurizado SOLO en el caracol exterior y descarga
    float rC = length(p.xy - C);
    float inScroll = max(cav2d + 0.008, (R_OUTER + 0.020) - rC);
    float inDuct = max(max(abs(p.x - 0.89) - 0.242, 1.32 - p.y), p.y - 2.47);
    float fl2d = min(inScroll, inDuct);
    float flVol = max(fl2d, max(-0.46 - p.z, p.z - 0.14));
    flVol = max(flVol, p.y - 2.47);
    if (flVol < m.x) m = vec2(flVol, 8.0);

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
    vec3 c = vec3(0.014, 0.019, 0.029) * hFade + vec3(0.068, 0.086, 0.116) * pow(max(0.0, d.y), 1.35);
    c += vec3(7.2, 7.6, 8.2) * smoothstep(0.76, 0.84, d.y) * (1.0 - smoothstep(0.28, 0.44, abs(d.x + 0.10)));
    c += vec3(4.5, 4.8, 5.4) * smoothstep(0.50, 0.80, d.z) * smoothstep(0.14, 0.52, d.y) * (1.0 - smoothstep(0.32, 0.60, abs(d.x)));
    c += vec3(3.6, 5.2, 7.5) * smoothstep(0.84, 0.94, -d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    c += vec3(7.0, 4.6, 2.4) * smoothstep(0.84, 0.94,  d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    c += vec3(2.0, 2.2, 2.6) * smoothstep(0.76, 0.92, d.z) * (1.0 - smoothstep(0.08, 0.28, abs(d.y - 0.14))) * hFade;
    c += vec3(1.1, 1.2, 1.4) * smoothstep(0.60, 0.95, d.z) * smoothstep(-0.10, 0.35, d.y);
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

void airShading(vec3 p, vec3 vDir, vec3 lKey, inout vec3 n, out vec3 deepCol, out vec3 glowCol, out float specBoost){
    vec2 q = p.xy - C;
    float r = length(q);
    float ang = atan(q.y, q.x);

    float u = mod(ang - TONGUE, TAU) / TAU;
    float wDis = smoothstep(1.58, 2.15, p.y) * smoothstep(0.45, 0.72, p.x);
    float press = clamp(mix(0.24 + 0.68 * u, 0.92, wDis), 0.0, 1.0);

    vec3 cCyan   = vec3(0.020, 0.48, 0.80);
    vec3 cAmber  = vec3(0.84,  0.42, 0.04);
    vec3 cOrange = vec3(0.94,  0.22, 0.01);
    vec3 bodyCol = (press < 0.55) ? mix(cCyan, cAmber, press / 0.55) : mix(cAmber, cOrange, (press - 0.55) / 0.45);
    vec3 streakTint = mix(vec3(0.25, 0.88, 1.0), vec3(1.0, 0.72, 0.22), press);

    float spiralCoord = ang - 2.0 * r - OMEGA * gT * 1.4;
    float sf1 = fbm2(vec2(spiralCoord * 4.5, r * 10.0 - gT * 2.8));
    float pf = fbm2(vec2((p.x - 0.89) * 14.0, p.y * 4.5 - gT * 3.4));
    float wPipe = smoothstep(1.72, 2.08, p.y) * smoothstep(0.48, 0.74, p.x);
    float stream = mix(smoothstep(0.30, 0.76, sf1), smoothstep(0.30, 0.76, pf), wPipe);

    n = normalize(n + vec3((sf1 - 0.5) * 0.06, (pf - 0.5) * 0.06, 0.0));
    specBoost = pow(max(dot(n, normalize(lKey + vDir)), 0.0), 140.0) * 2.2;
    deepCol = bodyCol * (0.72 + 0.44 * stream);
    glowCol = bodyCol * 0.22 + streakTint * (0.42 * stream);
}

vec3 trace(vec3 o, vec3 d, vec2 seed){
    vec3 col = vec3(0.0), weight = vec3(1.0);
    vec3 lKey = normalize(vec3(-2.4, 4.2, 3.8));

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
            col += weight * (vec3(0.040, 0.046, 0.058) * (0.9 + 0.22 * grain) * (0.16 * ao + 0.56 * light) + spill * 0.36) * fall;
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
            airShading(p, -d, lKey, n, fDeep, fGlow, specBoost);
            float ndv = clamp(dot(n, -d), 0.0, 1.0);
            vec3 F = vec3(0.065) + vec3(0.935) * pow(1.0 - ndv, 5.0);
            float depth = 0.40 + 0.60 * ao;
            col += weight * ((1.0 - F) * (fDeep * (0.28 * ao + 0.85 * light) * depth + fGlow * (0.68 + 0.32 * depth))
                 + vec3(0.95, 0.98, 1.0) * specBoost * (0.4 + 0.6 * ao));
            weight *= F * 0.94;
            vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
            o = p + 0.0025 * n;
            d = normalize(reflect(d, n) + 0.012 * vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0);
            seed += 3.7;
            continue;
        }

        vec3 F0 = vec3(0.65, 0.68, 0.72);
        float rough = 0.04;
        if (hit.y < 1.5){
            F0 = vec3(0.30, 0.35, 0.42);
            rough = 0.068;
            float mill = vnoise(p.xy * 65.0 + p.z * 25.0);
            F0 *= 0.92 + 0.12 * mill;
        } else if (hit.y < 2.5){
            F0 = vec3(0.76, 0.80, 0.86);
            rough = 0.028;
            float cnc = 0.5 + 0.5 * sin((p.x + p.y) * 115.0);
            F0 *= 0.95 + 0.08 * cnc;
        } else if (hit.y < 3.2){
            F0 = vec3(0.84, 0.87, 0.92);
            rough = 0.032;
        } else if (hit.y < 3.8){
            F0 = vec3(0.26, 0.33, 0.40);
            rough = 0.082;
        } else if (hit.y < 4.5){
            F0 = vec3(0.90, 0.93, 0.97);
            rough = 0.020;
        } else {
            F0 = vec3(0.14, 0.16, 0.20);
            rough = 0.095;
        }

        float ndv = clamp(dot(n, -d), 0.0, 1.0);
        vec3 F = F0 + (vec3(1.0) - F0) * pow(1.0 - ndv, 5.0);
        col += weight * F0 * (0.032 * ao + 0.082 * light);
        weight *= F * (0.72 + 0.28 * ao);

        vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
        o = p + 0.0022 * n;
        d = normalize(reflect(d, n) + rough * vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0);
        seed += 3.7;
    }
    return col;
}

// Flujo volumetrico translucido de baja presion (azul/celeste) entrando AXIALMENTE por el ojo del tambor
vec3 traceSuctionAir(vec3 ro, vec3 rd, float tMax, vec2 seed){
    vec3 acc = vec3(0.0);
    float t0 = 2.0;
    float t1 = min(tMax, 9.5);
    if (t1 <= t0) return vec3(0.0);
    const int STEPS = 32;
    float dt = (t1 - t0) / float(STEPS);
    float j = hash12(seed + 91.7);

    for (int i = 0; i < STEPS; i++){
        float t = t0 + (float(i) + j) * dt;
        vec3 p = ro + rd * t;
        vec2 q = p.xy - C;
        float r = length(q);
        float zFade = smoothstep(-0.42, -0.18, p.z) * (1.0 - smoothstep(0.95, 1.40, p.z));
        if (zFade <= 0.001) continue;

        float rMax = mix(0.54, 0.72, smoothstep(0.15, 1.30, p.z));
        float rMask = (1.0 - smoothstep(rMax - 0.16, rMax, r)) * smoothstep(0.08, 0.18, r);
        if (rMask <= 0.001) continue;

        float ang = atan(q.y, q.x);
        float swirl = ang - OMEGA * gT * 0.90 + max(0.0, 0.30 - p.z) * 1.15;
        float ribbons = pow(0.5 + 0.5 * cos(swirl * 6.0), 10.0);
        float flowPos = p.z + gT * 1.85 + r * 0.45;
        float wisp = fbm2(vec2(ang * 2.5, flowPos * 2.8));
        float chev = smoothstep(0.28, 0.92, 0.5 + 0.5 * sin(flowPos * 10.0));

        float dens = zFade * rMask * (0.58 * ribbons * (0.35 + 0.65 * chev) + 0.14 * wisp);
        vec3 airCol = mix(vec3(0.04, 0.56, 1.0), vec3(0.22, 0.92, 1.0), smoothstep(-0.30, 0.95, p.z));
        acc += airCol * dens * dt * 1.65;
    }
    return acc;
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
        float az = mix(-0.56, 0.56, s);
        float el = 0.22 + 0.06 * sin(s * PI);
        float dist = 6.20 - 0.42 * sin(s * PI);

        vec3 target = vec3(0.08, 1.32, -0.08);
        vec3 o = target + vec3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * dist;
        vec3 f = normalize(target - o);
        vec3 rgt = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
        vec3 up  = cross(rgt, f);

        vec2 lens = vec2(hash12(seed + 11.0), hash12(seed + 13.0)) - 0.5;
        o += (rgt * lens.x + up * lens.y) * 0.010;

        vec2 uv = (gl_FragCoord.xy + vec2(hash12(seed + 5.0), hash12(seed + 9.0)) - 0.5 - view.xy * 0.5) / view.y;
        vec3 rd = normalize(f * 1.85 + uv.x * rgt - uv.y * up);
        float tHit = 0.0;
        for (int k = 0; k < 64; k++){
            float dk = scene(o + tHit * rd).x;
            if (dk < 0.004 || tHit > 12.0) break;
            tHit += dk;
        }
        c += trace(o, rd, seed) + traceSuctionAir(o, rd, tHit, seed);
    }
    c /= float(NS);
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    gl_FragColor = vec4(pow(c, vec3(0.4545)), 1.0);
}
