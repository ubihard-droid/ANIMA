#version 330 compatibility
uniform vec3 view;
const float tau = 6.2831853;
const float SHUTTER = 0.0166667;

float gT;

float hash12(vec2 p){
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float hash11(float p){
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

float ring(vec2 p, vec2 dim, float b){
    vec2 d = abs(p) - dim + b;
    return min(max(d.x, d.y), 0.0) + length(max(d, 0.0)) - b;
}

vec2 scene(vec3 p){
    float r = length(p.xz), a = atan(p.z, p.x);
    vec2 q = vec2(r - 1.54, p.y);

    float track = max(ring(vec2(abs(q.x) - 0.525, p.y), vec2(0.218, 0.48), 0.038), 0.375 - length(q));
    track = max(track, 0.013 - length(vec2(abs(q.x) - 0.61, p.y - 0.48)));

    float k = tau / 11.0;
    float cageAng = 0.571198664 * gT;
    float b = mod(a - cageAng + k * 0.5, k) - k * 0.5;
    vec2 local = vec2(r * cos(b) - 1.54, r * sin(b));
    float ball = length(vec3(local, p.y));

    float cage = max(ring(q, vec2(0.140, 0.135), 0.020), 0.395 - ball);
    float rivet = length(vec3(r * cos(k * 0.5 - abs(b)) - 1.54, r * sin(k * 0.5 - abs(b)), p.y - 0.135)) - 0.048;
    cage = min(cage, rivet);

    vec2 m = vec2(track, 1.0);
    if (ball - 0.37 < m.x) m = vec2(ball - 0.37, 2.0);
    if (cage < m.x) m = vec2(cage, 3.0);
    if (p.y + 0.48 < m.x) m = vec2(p.y + 0.48, 0.0);
    return m;
}

vec3 normal(vec3 p){
    vec2 e = vec2(0.00045, 0.0);
    return normalize(vec3(
        scene(p + e.xyy).x - scene(p - e.xyy).x,
        scene(p + e.yxy).x - scene(p - e.yxy).x,
        scene(p + e.yyx).x - scene(p - e.yyx).x
    ));
}

vec3 studio(vec3 d){
    vec3 c = vec3(0.012, 0.016, 0.026) + vec3(0.075, 0.095, 0.130) * max(0.0, d.y);
    c += vec3(6.8, 7.2, 8.0) * smoothstep(0.86, 0.885, d.y) * (1.0 - smoothstep(0.30, 0.37, abs(d.x + 0.21)));
    c += vec3(3.8, 4.5, 5.8) * smoothstep(0.955, 0.972, d.x);
    c += vec3(6.2, 5.2, 3.8) * smoothstep(0.972, 0.985, -d.z);
    c += vec3(2.4) * smoothstep(0.88, 0.92, -d.x) * (1.0 - smoothstep(0.16, 0.20, abs(d.z - 0.23)));
    c += vec3(0.55, 0.62, 0.70) * smoothstep(0.84, 0.99, d.z) * smoothstep(0.05, 0.42, d.y);
    return c;
}

float shadow(vec3 p, vec3 l){
    float t = 0.012, s = 1.0;
    for (int i = 0; i < 44; i++){
        float d = scene(p + t * l).x;
        s = min(s, 11.0 * d / t);
        if (s < 0.01 || t > 4.0) break;
        t += max(d, 0.008);
    }
    return clamp(s, 0.0, 1.0);
}

float distRaySeg(vec3 ro, vec3 rd, float tMax, vec3 a, vec3 b){
    vec3 ba = b - a;
    vec3 oa = ro - a;
    float d0 = dot(rd, rd);
    float b0 = dot(rd, ba);
    float c0 = dot(ba, ba);
    float d1 = dot(rd, oa);
    float e1 = dot(ba, oa);
    float denom = d0 * c0 - b0 * b0;
    float s = 0.0, t = 0.0;
    if (abs(denom) > 1e-6){
        s = clamp((b0 * e1 - c0 * d1) / denom, 0.0, tMax);
        t = (b0 * s + e1) / c0;
    } else {
        t = 0.5;
    }
    t = clamp(t, 0.0, 1.0);
    s = clamp(dot(a + t * ba - ro, rd), 0.0, tMax);
    return length((ro + s * rd) - (a + t * ba));
}

// Rayos azules finos tipo bobina Tesla JUSTO en los 2 entrehierros reales bola <-> pista
vec3 edmSparks(vec3 ro, vec3 rd, float tMax){
    vec3 acc = vec3(0.0);
    float cageAng = 0.571198664 * gT;
    float k = tau / 11.0;
    float tick = floor(gT * 22.0);

    for (int i = 0; i < 11; i++){
        float fi = float(i);
        if (hash11(fi * 13.7 + tick * 7.3) < 0.58) continue;

        float ang = cageAng + fi * k;
        vec3 dir = vec3(cos(ang), 0.0, sin(ang));
        vec3 tanv = vec3(-sin(ang), 0.0, cos(ang));

        for (int g = 0; g < 2; g++){
            float rA = (g == 0) ? 1.11 : 1.83;
            float rB = (g == 0) ? 1.25 : 1.97;
            float yBase = 0.14 + (hash11(fi * 23.1 + tick * 5.3 + float(g) * 17.0) - 0.5) * 0.10;
            float tOff  = (hash11(fi * 41.7 + tick * 9.1 + float(g) * 29.0) - 0.5) * 0.10;

            vec3 prevP = dir * rA + tanv * tOff + vec3(0.0, yBase, 0.0);
            float minD = 100.0;
            for (int seg = 1; seg <= 4; seg++){
                float u = float(seg) / 4.0;
                float rCur = mix(rA, rB, u);
                float env = sin(u * 3.1415926);
                float jSeed = fi * 31.7 + tick * 19.3 + float(g) * 53.0 + float(seg) * 11.1;
                float jT = (hash11(jSeed) - 0.5) * 0.10 * env;
                float jY = (hash11(jSeed + 47.0) - 0.5) * 0.09 * env;
                vec3 curP = dir * rCur + tanv * (tOff + jT) + vec3(0.0, yBase + 0.05 * env + jY, 0.0);
                minD = min(minD, distRaySeg(ro, rd, tMax + 0.25, prevP, curP));

                if (seg == 2){
                    vec3 branchEnd = curP + tanv * ((hash11(jSeed + 123.0) - 0.5) * 0.11)
                                          + vec3(0.0, 0.08 + hash11(jSeed + 157.0) * 0.05, 0.0);
                    float db = distRaySeg(ro, rd, tMax + 0.25, curP, branchEnd);
                    acc += vec3(0.80, 0.94, 1.0) * exp(-db * db * 9500.0) * 5.5
                         + vec3(0.10, 0.58, 1.0) * exp(-db * db * 650.0) * 0.65;
                }
                prevP = curP;
            }
            float flash = 0.75 + 0.55 * hash11(fi * 51.0 + tick * 17.0 + float(g) * 13.0);
            float core = exp(-minD * minD * 6800.0) * 12.0 * flash;
            float halo = exp(-minD * minD * 420.0) * 1.15 * flash;
            acc += vec3(0.90, 0.97, 1.0) * core + vec3(0.12, 0.60, 1.0) * halo;
        }
    }
    return acc;
}

vec3 trace(vec3 o, vec3 d, vec2 seed){
    vec3 col = vec3(0.0), weight = vec3(1.0);

    for (int j = 0; j < 5; j++){
        float t = 0.0;
        vec2 hit = vec2(100.0, 0.0);
        for (int i = 0; i < 120; i++){
            hit = scene(o + t * d);
            if (hit.x < 0.0004 || t > 28.0) break;
            t += hit.x;
        }
        if (t > 28.0 || hit.x > 0.0015){
            col += weight * studio(d) * (j == 0 ? 1.0 : 0.90);
            break;
        }
        vec3 p = o + d * t, n = normal(p);
        vec3 l = normalize(vec3(-3.0, 5.0, -2.0));
        float ao = clamp(0.5 * scene(p + n * 0.1).x / 0.1 + 0.5 * scene(p + n * 0.36).x / 0.36, 0.0, 1.0);
        float light = max(dot(n, l), 0.0) * shadow(p + n * 0.002, l);
        float grain = hash12(floor(p.xz * 700.0));

        if (hit.y == 0.0){
            vec2 off = p.xz - vec2(-0.8, -0.8);
            float fall = exp(-0.11 * dot(off, off));
            vec3 spill = vec3(0.02, 0.08, 0.18) * exp(-0.45 * abs(length(p.xz) - 1.54));
            col += weight * (vec3(0.050, 0.055, 0.068) * (0.9 + 0.25 * grain) * (0.16 * ao + 0.52 * light) + spill * 0.45) * fall;
            float ndv = clamp(dot(n, -d), 0.0, 1.0);
            vec3 F = vec3(0.04) + vec3(0.96) * pow(1.0 - ndv, 5.0);
            weight *= F * (0.75 + 0.25 * ao) * fall;
            if (j == 4 || fall < 0.04) break;
            vec2 rr = vec2(hash12(seed + 19.0), hash12(seed + 23.0)) - 0.5;
            o = p + 0.002 * n;
            d = normalize(reflect(d, n) + vec3(rr.x, rr.y, hash12(seed + 29.0) - 0.5) * 0.045);
            seed += 3.0;
            continue;
        }

        vec3 F0 = (hit.y == 3.0) ? vec3(0.92, 0.49, 0.14) : (hit.y == 2.0) ? vec3(0.86, 0.89, 0.93) : vec3(0.62, 0.65, 0.70);
        float rough = (hit.y == 2.0) ? 0.012 : (hit.y == 3.0) ? 0.070 : 0.044;

        if (hit.y == 1.0){
            float r = length(p.xz);
            float a = atan(p.z, p.x);
            float inGroove = smoothstep(0.18, 0.02, abs(abs(r - 1.54) - 0.37));
            float flute = pow(0.5 + 0.5 * sin(a * 88.0), 4.0) * inGroove;
            float pit = hash12(floor(vec2(a * 260.0, p.y * 260.0))) * inGroove;
            F0 = mix(F0, vec3(0.30, 0.36, 0.48), flute * 0.72 + step(0.82, pit) * 0.38);
            rough += flute * 0.14 + step(0.82, pit) * 0.06;
            n = normalize(n + vec3(-sin(a), 0.0, cos(a)) * flute * 0.14);
        }
        if (hit.y == 2.0){
            float eq = 1.0 - smoothstep(0.0, 0.22, abs(p.y));
            float bp = hash12(floor(vec2(atan(p.z, p.x) * 240.0, p.y * 240.0)));
            if (bp > 0.88 && eq > 0.2){
                F0 = mix(F0, vec3(0.32, 0.40, 0.54), 0.55 * eq);
                rough += 0.08 * eq;
            }
        }

        float ndv = clamp(dot(n, -d), 0.0, 1.0);
        vec3 F = F0 + (vec3(1.0) - F0) * pow(1.0 - ndv, 5.0);
        col += weight * F0 * (0.024 * ao + 0.072 * light);
        weight *= F * (0.64 + 0.36 * ao);

        vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
        o = p + 0.002 * n;
        d = normalize(reflect(d, n) + rough * vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0);
        seed += 3.0;
    }
    return col;
}

void main(){
    vec3 c = vec3(0.0);
    const int NS = 64;
    for (int i = 0; i < NS; i++){
        float fi = float(i);
        vec2 seed = gl_FragCoord.xy + fi * 29.0;
        gT = view.z + (hash12(seed + 3.0) - 0.5) * SHUTTER;

        float a = 0.25 + 0.45 * sin(gT * 0.4189);
        float el = 0.72 + 0.14 * sin(gT * 0.4189 - 0.3);
        vec3 o = vec3(sin(a) * cos(el), sin(el), cos(a) * cos(el)) * 6.35;
        vec3 f = normalize(-o), u = normalize(cross(f, vec3(0.0, 1.0, 0.0))), v = cross(u, f);
        vec2 lens = vec2(hash12(seed + 11.0), hash12(seed + 13.0)) - 0.5;
        o += (u * lens.x + v * lens.y) * 0.014;
        vec2 uv = (gl_FragCoord.xy + vec2(hash12(seed + 5.0), hash12(seed + 9.0)) - 0.5 - view.xy * 0.5) / view.y;
        vec3 rd = normalize(f * 1.68 + uv.x * u - uv.y * v);

        float tHit = 0.0;
        for (int k = 0; k < 80; k++){
            float dk = scene(o + tHit * rd).x;
            if (dk < 0.0025 || tHit > 14.0) break;
            tHit += dk;
        }
        c += trace(o, rd, seed) + edmSparks(o, rd, tHit);
    }
    c /= float(NS);
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    gl_FragColor = vec4(pow(c, vec3(0.4545)), 1.0);
}
