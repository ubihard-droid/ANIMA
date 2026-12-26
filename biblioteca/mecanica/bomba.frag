#version 330 compatibility
uniform vec3 view;
const float PI = 3.14159265359;
const float TAU = 6.28318530718;
const float SHUTTER = 0.0166667; // 0.5 cuadro a 30 fps

// Geometria parametrica de la bomba de engranajes hidraulica (ejes paralelos a Z)
const vec2 C1 = vec2(0.0, 1.82); // Engranaje motriz superior (gira horario)
const vec2 C2 = vec2(0.0, 0.82); // Engranaje conducido inferior (gira antihorario)
const float R_PITCH = 0.50;
const float R_ROOT  = 0.402;
const float R_OUT   = 0.582;
const float R_CAV   = 0.592;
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

float sdBox2(vec2 p, vec2 b, float r){
    vec2 d = abs(p) - b + r;
    return min(max(d.x, d.y), 0.0) + length(max(d, 0.0)) - r;
}

float sdBox3(vec3 p, vec3 b, float r){
    vec3 d = abs(p) - b + r;
    return min(max(d.x, max(d.y, d.z)), 0.0) + length(max(d, 0.0)) - r;
}

// Reutilizado de rodamiento2.frag: seccion anular redondeada
float ring2(vec2 p, vec2 dim, float b){
    vec2 d = abs(p) - dim + b;
    return min(max(d.x, d.y), 0.0) + length(max(d, 0.0)) - b;
}

// Engranaje evolvente robusto de bomba hidraulica (12 dientes, cresta amplia de sellado)
float gear2d(vec2 q, float N, float rRoot, float rOut, float rHole, float ang){
    q = rot2(q, ang);
    float rr = length(q);
    float a  = atan(q.y, q.x);
    float k  = TAU / N;
    float ai = mod(a + k * 0.5, k) - k * 0.5;
    vec2 l   = vec2(rr * cos(ai), rr * sin(ai));

    // Flanco evolvente robusto (~20 deg, espesor real en cresta para sello hidraulico)
    float hwPitch = 0.0685;
    vec2 fn = normalize(vec2(0.24, 1.0));
    float flank = dot(vec2(l.x - R_PITCH, abs(l.y) - hwPitch), fn);
    float tip   = l.x - rOut;
    float radT  = 0.008;
    vec2 qT     = vec2(flank, tip) + radT;
    float tooth = length(max(qT, 0.0)) + min(max(qT.x, qT.y), 0.0) - radT;

    float d = smin(tooth, rr - rRoot, 0.015);
    return max(d, rHole - rr);
}

// Engranaje 3D con bisel CNC y cajera frontal para el rodamiento
float gear3d(vec3 p, vec2 c, float ang){
    vec2 q = p.xy - c;
    float r = length(q);
    float d2 = gear2d(q, 12.0, R_ROOT, R_OUT, 0.136, ang);
    float dz = abs(p.z) - 0.252;
    float g  = max(d2, dz);
    float bev = (d2 + dz) * 0.7071 + 0.0085;
    g = max(g, bev);
    // Cajera mecanizada en la cara frontal para alojar el rodamiento
    float pocket = max(r - 0.358, 0.195 - p.z);
    g = max(g, -pocket);
    return g;
}

// Rodamiento de bolas completo reutilizando la matematica de rodamiento2.frag (eje en Z)
vec2 bearing3d(vec3 p, vec2 c, float zc, float cageAng){
    vec2 q = p.xy - c;
    float r = length(q);
    float a = atan(q.y, q.x);
    float pz = p.z - zc;

    const float Rp = 0.246;
    const float Rb = 0.047;
    vec2 rp = vec2(r - Rp, pz);

    // Pistas interior y exterior con garganta toroidal y bisel
    float races = max(ring2(vec2(abs(rp.x) - 0.074, pz), vec2(0.036, 0.066), 0.007), 0.049 - length(rp));
    races = max(races, 0.003 - length(vec2(abs(rp.x) - 0.088, pz - 0.066)));

    // 10 bolas cromadas girando a 0.5 * omega (cinematica planetaria real)
    float k = TAU / 10.0;
    float b = mod(a - cageAng + k * 0.5, k) - k * 0.5;
    vec2 loc = vec2(r * cos(b) - Rp, r * sin(b));
    float ballDist = length(vec3(loc, pz));
    float balls = ballDist - Rb;

    // Jaula de bronce con remaches entre bolas
    float cage = max(ring2(rp, vec2(0.025, 0.032), 0.005), 0.052 - ballDist);
    float rivet = length(vec3(r * cos(k * 0.5 - abs(b)) - Rp, r * sin(k * 0.5 - abs(b)), pz - 0.031)) - 0.011;
    cage = min(cage, rivet);

    vec2 m = vec2(races, 4.0);
    if (balls < m.x) m = vec2(balls, 5.0);
    if (cage  < m.x) m = vec2(cage,  6.0);
    return m;
}

// Cavidad principal figura-8 alrededor de los dos engranajes
float fig8Cavity2d(vec2 xy){
    return min(length(xy - C1) - R_CAV, length(xy - C2) - R_CAV);
}

// Camaras laterales de transicion entre los conductos y la zona de engranado
float portPlenum2d(vec2 xy){
    float plenL = sdBox2(xy - vec2(-0.52, 1.32), vec2(0.24, 0.215), 0.09);
    float plenR = sdBox2(xy - vec2( 0.52, 1.32), vec2(0.24, 0.215), 0.09);
    return min(plenL, plenR);
}

// Escena completa: vec2(distancia, materialID)
// IDs: 0=mesa, 1=carcasa exterior, 2=plano de corte CNC, 3/3.5=engranajes acero,
//      4=ejes y pistas, 5=bolas cromo, 6=jaula bronce, 7=bulones/sello negro, 8=aceite hidraulico
vec2 scene(vec3 p){
    // Caja envolvente conservadora (margen > 0.36 evita artefacto de AO sobre la mesa y=0)
    float dBound = sdBox3(p - vec3(0.0, 1.34, 0.05), vec3(1.75, 1.40, 0.85), 0.0);
    if (dBound > 0.36) return vec2(min(p.y, dBound), 0.0);

    vec2 m = vec2(p.y, 0.0);

    // Rotacion sincronizada real: superior horario (-), inferior antihorario (+)
    float a1 = -OMEGA * gT;
    float a2 =  OMEGA * gT + PI / 12.0;

    // 1. ENGRANAJES SINCRONIZADOS
    float dg1 = gear3d(p, C1, a1);
    float dg2 = gear3d(p, C2, a2);
    float dGears = min(dg1, dg2);
    if (dg1 < m.x) m = vec2(dg1, 3.0);
    if (dg2 < m.x) m = vec2(dg2, 3.5);

    // 2. EJES Y RODAMIENTOS
    vec2 q1 = p.xy - C1;
    float r1 = length(q1);
    float sh1 = max(r1 - 0.135, max(-0.58 - p.z, p.z - 0.72));
    sh1 = max(sh1, (r1 - 0.135 + p.z - 0.72) * 0.7071 + 0.013);
    // Chavetero mecanizado en eje motriz superior + centro de torneado en punta
    vec2 q1r = rot2(q1, a1);
    float keyway = sdBox3(vec3(q1r.x, q1r.y - 0.128, p.z - 0.54), vec3(0.032, 0.030, 0.155), 0.004);
    sh1 = max(sh1, -keyway);
    float sh1Center = length(vec3(q1, p.z - 0.735)) - 0.036;
    sh1 = max(sh1, -sh1Center);
    // Ranura de anillo de retencion (Seeger) frente al rodamiento
    float grooveRing = max(0.126 - r1, abs(p.z - 0.368) - 0.008);
    sh1 = max(sh1, -grooveRing);

    vec2 q2 = p.xy - C2;
    float r2 = length(q2);
    float sh2 = max(r2 - 0.135, max(-0.58 - p.z, p.z - 0.378));
    sh2 = max(sh2, (r2 - 0.135 + p.z - 0.378) * 0.7071 + 0.011);
    float dimple2 = length(vec3(q2, p.z - 0.392)) - 0.036;
    sh2 = max(sh2, -dimple2);

    float dShafts = min(sh1, sh2);
    if (dShafts < m.x) m = vec2(dShafts, 4.0);

    vec2 brg1 = bearing3d(p, C1, 0.274, 0.5 * a1);
    vec2 brg2 = bearing3d(p, C2, 0.274, 0.5 * a2);
    if (brg1.x < m.x) m = brg1;
    if (brg2.x < m.x) m = brg2;

    // 3. CARCASA METALICA EN CORTE CNC
    float ext1 = length(p.xy - C1) - 0.79;
    float ext2 = length(p.xy - C2) - 0.79;
    float body2d = smin(ext1, ext2, 0.22);
    float b1 = length(p.xy - vec2(-0.56, 2.38)) - 0.14;
    float b2 = length(p.xy - vec2( 0.56, 2.38)) - 0.14;
    float b3 = length(p.xy - vec2( 0.00, 2.58)) - 0.14;
    float b4 = length(p.xy - vec2(-0.56, 0.26)) - 0.14;
    float b5 = length(p.xy - vec2( 0.56, 0.26)) - 0.14;
    body2d = smin(body2d, min(min(b1, b2), min(b3, min(b4, b5))), 0.05);

    float body3d = max(body2d, max(-0.52 - p.z, p.z - 0.275));
    body3d = max(body3d, (body2d + p.z - 0.275) * 0.7071 + 0.012);
    body3d = max(body3d, (body2d - p.z - 0.52) * 0.7071 + 0.018);

    // Base pedestal mecanizada apoyada en y = 0
    float baseFoot = sdBox3(p - vec3(0.0, 0.11, -0.12), vec3(1.06, 0.11, 0.39), 0.018);
    float baseNeck = sdBox3(p - vec3(0.0, 0.30, -0.12), vec3(0.68, 0.16, 0.36), 0.02);
    float baseAll  = smin(baseFoot, baseNeck, 0.05);
    float housing  = smin(body3d, baseAll, 0.04);

    // Conductos laterales con bridas en corte longitudinal limpio a z = +0.16
    float rPipe = length(vec2(p.y - 1.32, p.z));
    float pipeExt = max(rPipe - 0.31, abs(p.x) - 1.44);
    float flange  = max(rPipe - 0.45, abs(abs(p.x) - 1.36) - 0.08);
    flange = max(flange, (rPipe - 0.45 + abs(abs(p.x) - 1.36) - 0.08) * 0.7071 + 0.012);
    float portsExt = smin(pipeExt, flange, 0.025);
    portsExt = max(portsExt, p.z - 0.16);
    housing = smin(housing, portsExt, 0.032);

    // Vaciado interior figura-8 (abierto al corte frontal)
    float cavFig8 = max(fig8Cavity2d(p.xy), -0.268 - p.z);
    // Vaciado de camaras de succion/descarga y conductos cilindricos (corte escalonado limpio)
    float cavPlenum = max(portPlenum2d(p.xy), -0.24 - p.z);
    float borePipe = max(rPipe - 0.215, abs(p.x) - 1.52);
    // Corte frontal escalonado sobre la embocadura del conducto (solo z > 0.16 cuando |x| > 0.42 y |y-1.32| < 0.22)
    float portCut = sdBox3(p - vec3(0.0, 1.32, 0.24), vec3(1.55, 0.215, 0.12), 0.015);
    float cavTotal = min(cavFig8, min(borePipe, smin(cavPlenum, portCut, 0.02)));
    housing = max(housing, -cavTotal);

    // Alojamientos traseros de los ejes
    float rearBore = min(length(q1), length(q2)) - 0.145;
    housing = max(housing, -rearBore);

    // Agujeros pasantes en las bridas laterales (arriba y abajo del conducto)
    float fBoltY = abs(p.y - 1.32) - 0.375;
    float fBoltHoles = max(length(vec2(fBoltY, p.z + 0.02)) - 0.036, abs(abs(p.x) - 1.36) - 0.10);
    housing = max(housing, -fBoltHoles);

    // Ranura de sello O-ring SOLO sobre la cara solida de la carcasa (interrumpida limpiamente en los puertos)
    float oRingArc = abs(min(length(p.xy - C1) - 0.675, length(p.xy - C2) - 0.675)) - 0.015;
    // Mascara que impide que el O-ring cruce la entrada o salida de aceite
    float portClear = 0.255 - abs(p.y - 1.32); // positivo en la franja de los puertos
    float oRingMask = max(oRingArc, min(portClear, abs(p.x) - 0.34));
    float oRingGroove = max(oRingMask, 0.258 - p.z);
    housing = max(housing, -oRingGroove);

    // Alojamientos avellanados para los 5 bulones frontales
    float holes = min(min(length(p.xy - vec2(-0.56, 2.38)), length(p.xy - vec2(0.56, 2.38))),
                  min(length(p.xy - vec2(0.00, 2.58)),
                  min(length(p.xy - vec2(-0.56, 0.26)), length(p.xy - vec2(0.56, 0.26))))) - 0.068;
    housing = max(housing, -max(holes, 0.235 - p.z));

    if (housing < m.x){
        bool isCutFace = (p.z > 0.264 && body2d < 0.02) || (abs(p.x) > 0.64 && p.z > 0.148 && rPipe < 0.46);
        m = vec2(housing, isCutFace ? 2.0 : 1.0);
    }

    // 4. SELLO O-RING (en zona solida) Y BULONES ALLEN OXIDADO NEGRO (ID 7)
    float sealArc = abs(min(length(p.xy - C1) - 0.675, length(p.xy - C2) - 0.675)) - 0.012;
    float seal = max(max(sealArc, min(0.255 - abs(p.y - 1.32), abs(p.x) - 0.34)), abs(p.z - 0.268) - 0.010);

    float boltHeads = max(holes + 0.008, abs(p.z - 0.252) - 0.018);
    float hexHole = holes + 0.036;
    boltHeads = max(boltHeads, -max(hexHole, 0.256 - p.z));

    vec2 footP = vec2(abs(p.x) - 0.88, abs(p.z + 0.12) - 0.22);
    float footBolts = max(length(footP) - 0.055, abs(p.y - 0.235) - 0.035);
    float footHex   = max(length(footP) - 0.026, 0.255 - p.y);
    footBolts = max(footBolts, -footHex);

    float dDark = min(seal, min(boltHeads, footBolts));
    if (dDark < m.x) m = vec2(dDark, 7.0);

    // 5. ACEITE HIDRAULICO EN CIRCULACION (ID 8)
    // Superficie frontal continua desde la cavidad (z=0.208) hasta el corte del conducto (z=0.142) sin escalon
    float zOilFront = mix(0.208, 0.142, smoothstep(0.46, 0.72, abs(p.x)));
    float oilCav = max(fig8Cavity2d(p.xy) + 0.002, -0.265 - p.z);
    float oilPortCore = smin(
        max(portPlenum2d(p.xy) + 0.004, -0.23 - p.z),
        max(rPipe - 0.212, abs(p.x) - 1.43),
        0.025
    );
    float oilVol = smin(oilCav, oilPortCore, 0.024);
    // Corte frontal con leve menisco redondeado para captar brillo liquido
    float zCut = p.z - zOilFront;
    oilVol = max(oilVol, zCut);
    oilVol = max(oilVol, (oilVol + zCut) * 0.7071 + 0.007);
    // Restar los engranajes y ejes para que el aceite rodee exactamente cada diente
    oilVol = max(oilVol, -dGears + 0.0025);
    oilVol = max(oilVol, -dShafts + 0.0025);
    if (oilVol < m.x) m = vec2(oilVol, 8.0);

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

// Entorno de estudio infinito SIN linea de horizonte (ciclorama negro-pizarra suave)
vec3 studio(vec3 d){
    // Arriba del horizonte crece suavemente desde 0 -> elimina cualquier corte con la mesa
    float hFade = smoothstep(0.0, 0.28, d.y);
    vec3 c = vec3(0.014, 0.019, 0.028) * hFade + vec3(0.065, 0.082, 0.110) * pow(max(0.0, d.y), 1.35);
    // Gran softbox cenital principal
    c += vec3(7.2, 7.6, 8.2) * smoothstep(0.76, 0.84, d.y) * (1.0 - smoothstep(0.28, 0.44, abs(d.x + 0.10)));
    // Softbox frontal-superior (da volumen especular al corte CNC, dientes y rodamientos)
    c += vec3(4.2, 4.5, 5.0) * smoothstep(0.52, 0.80, d.z) * smoothstep(0.16, 0.52, d.y) * (1.0 - smoothstep(0.32, 0.60, abs(d.x)));
    // Luz de recorte izquierda fria (realza silueta de entrada azul)
    c += vec3(3.6, 4.8, 6.8) * smoothstep(0.84, 0.94, -d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    // Luz de recorte derecha calida (realza silueta de salida naranja)
    c += vec3(6.8, 4.6, 2.6) * smoothstep(0.84, 0.94,  d.x) * (1.0 - smoothstep(0.20, 0.46, abs(d.y - 0.24)));
    // Banda especular media-frontal + rebote suave frontal para realzar el acero mecanizado de frente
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

// Sombreado organico de aceite hidraulico liquido: flujo laminar en conductos + bolsillos en dientes
void oilShading(vec3 p, vec3 vDir, vec3 lKey, inout vec3 n, out vec3 deepCol, out vec3 glowCol, out float specBoost){
    // Gradiente de presion real: entrada azul (-X) -> transicion gradual por arcos exteriores -> salida naranja (+X)
    float press = smoothstep(-0.52, 0.52, p.x);

    vec3 deepBlue   = vec3(0.006, 0.14, 0.52);
    vec3 midCyan    = vec3(0.015, 0.42, 0.68);
    vec3 midAmber   = vec3(0.76,  0.34, 0.02);
    vec3 deepOrange = vec3(0.86,  0.16, 0.005);

    vec3 bodyCol;
    if (press < 0.42){
        bodyCol = mix(deepBlue, midCyan, press / 0.42);
    } else if (press < 0.62){
        bodyCol = mix(midCyan, midAmber, (press - 0.42) / 0.20);
    } else {
        bodyCol = mix(midAmber, deepOrange, (press - 0.62) / 0.38);
    }

    vec3 streakTint = mix(vec3(0.16, 0.78, 1.0), vec3(1.0, 0.68, 0.14), press);

    // Mezcla continua entre flujo laminar en conductos y flujo circunferencial en bolsillos (sin costura)
    float wPipe = smoothstep(0.42, 0.66, abs(p.x));

    // Flujo laminar en conductos hacia +X
    float dy = p.y - 1.32;
    float vel = (p.x > 0.0 ? 2.55 : 2.10) * (1.0 - 0.35 * clamp(abs(dy) / 0.22, 0.0, 1.0));
    vec2 uv1 = vec2(p.x * 2.6 - gT * vel, dy * 13.5);
    vec2 uv2 = vec2(p.x * 5.2 - gT * vel * 1.25 + 4.3, dy * 24.0);
    float pf1 = fbm2(uv1);
    float pf2 = fbm2(uv2);
    float streamP = smoothstep(0.36, 0.78, 0.65 * pf1 + 0.35 * pf2);
    float sparkleP = 0.0;
    {
        vec2 bCell = vec2(p.x * 8.5 - gT * vel * 3.2, dy * 18.0);
        vec2 bId = floor(bCell);
        vec2 bF  = fract(bCell) - 0.5;
        float rnd = hash12(bId);
        if (rnd > 0.62){
            vec2 off = vec2(fract(rnd * 13.7) - 0.5, fract(rnd * 29.3) - 0.5) * 0.45;
            sparkleP = exp(-dot(bF - off, bF - off) * 34.0) * 0.85;
        }
    }
    vec2 gradP = vec2(pf1 - 0.5, (pf2 - 0.5) * 1.4);

    // Flujo circunferencial dentro de los bolsillos entre dientes y carcasa
    bool topHalf = (p.y >= 1.32);
    vec2 q = p.xy - (topHalf ? C1 : C2);
    float r = length(q);
    float ang = atan(q.y, q.x);
    float adv = topHalf ? (ang + OMEGA * gT) : (ang - OMEGA * gT);
    vec2 cUV = vec2(adv * 5.2, (r - 0.42) * 18.0);
    float cf1 = fbm2(cUV);
    float cf2 = fbm2(cUV * 1.9 + vec2(-gT * 1.2, 2.7));
    float outerArc = smoothstep(0.38, 0.57, r);
    float streamC = mix(0.22, 1.0, outerArc) * smoothstep(0.32, 0.76, 0.6 * cf1 + 0.4 * cf2);
    float sparkleC = 0.0;
    {
        vec2 bCell = vec2(adv * 11.0, (r - 0.40) * 28.0);
        vec2 bId = floor(bCell);
        vec2 bF  = fract(bCell) - 0.5;
        float rnd = hash12(bId);
        if (rnd > 0.65){
            vec2 off = vec2(fract(rnd * 19.1) - 0.5, fract(rnd * 41.3) - 0.5) * 0.4;
            sparkleC = exp(-dot(bF - off, bF - off) * 30.0) * outerArc;
        }
    }
    vec2 gradC = vec2(cf1 - 0.5, cf2 - 0.5) * 1.3;

    float stream = mix(streamC, streamP, wPipe);
    float sparkle = mix(sparkleC, sparkleP, wPipe);
    vec2 flowGrad = mix(gradC, gradP, wPipe);

    // Ondulacion humeda sutil en la normal del liquido
    n = normalize(n + vec3(flowGrad.x * 0.08, flowGrad.y * 0.08, 0.0));

    // Destellos especulares directos tipo liquido viscoso bajo luces de estudio
    vec3 hKey = normalize(lKey + vDir);
    vec3 hTop = normalize(normalize(vec3(0.3, 1.0, 0.8)) + vDir);
    float sp1 = pow(max(dot(n, hKey), 0.0), 160.0) * 2.4;
    float sp2 = pow(max(dot(n, hTop), 0.0), 80.0) * 1.1;
    specBoost = sp1 + sp2;

    // Color profundo de aceite translucido + luminiscencia concentrada en estelas y burbujas
    deepCol = bodyCol * (0.75 + 0.45 * stream);
    glowCol = bodyCol * 0.22 + streakTint * (0.34 * stream + 0.65 * sparkle);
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

        // 0: Mesa de estudio infinita oscura con reflejo realista y caida sin horizonte
        if (hit.y < 0.5){
            vec2 off = p.xz;
            float fall = exp(-0.085 * dot(off, off));
            vec3 spill = vec3(0.012, 0.055, 0.14) * exp(-1.3 * dot(p.xz - vec2(-1.05, 0.15), p.xz - vec2(-1.05, 0.15)))
                       + vec3(0.15, 0.042, 0.008) * exp(-1.3 * dot(p.xz - vec2( 1.05, 0.15), p.xz - vec2( 1.05, 0.15)));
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

        // 8: Aceite hidraulico brillante, translucido y con flujo animado
        if (hit.y > 7.5){
            vec3 oilDeep, oilGlow;
            float specBoost;
            oilShading(p, -d, lKey, n, oilDeep, oilGlow, specBoost);
            float ndv = clamp(dot(n, -d), 0.0, 1.0);
            vec3 F = vec3(0.065) + vec3(0.935) * pow(1.0 - ndv, 5.0);
            float depth = 0.35 + 0.65 * ao;
            col += weight * ((1.0 - F) * (oilDeep * (0.25 * ao + 0.90 * light) * depth + oilGlow * (0.65 + 0.35 * depth))
                 + vec3(0.95, 0.98, 1.0) * specBoost * (0.4 + 0.6 * ao));
            weight *= F * 0.95;
            vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
            vec3 jit = vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0;
            o = p + 0.0025 * n;
            d = normalize(reflect(d, n) + 0.012 * jit);
            seed += 3.7;
            continue;
        }

        // Materiales metalicos PBR (acero mecanizado sin moire)
        vec3 F0 = vec3(0.65, 0.68, 0.72);
        float rough = 0.04;

        if (hit.y < 1.5){
            // 1: Carcasa exterior acero fundido/mecanizado oscuro
            F0 = vec3(0.40, 0.44, 0.50);
            rough = 0.064;
            float mill = vnoise(p.xy * 65.0 + p.z * 25.0);
            F0 *= 0.92 + 0.12 * mill;
            n = normalize(n + vec3(mill - 0.5, vnoise(p.yz * 65.0) - 0.5, 0.0) * 0.012);
        } else if (hit.y < 2.5){
            // 2: Plano de corte CNC con rayado fino de fresado frontal (suave, sin aliasing)
            F0 = vec3(0.76, 0.79, 0.84);
            rough = 0.028;
            float cnc = 0.5 + 0.5 * sin((p.x + p.y) * 115.0);
            F0 *= 0.95 + 0.08 * cnc;
            n = normalize(n + vec3(0.707, 0.707, 0.0) * 0.009 * (cnc - 0.5));
        } else if (hit.y < 3.8){
            // 3 & 3.5: Engranajes de acero rectificado con marcas concentricas suaves
            F0 = (hit.y < 3.25) ? vec3(0.80, 0.83, 0.88) : vec3(0.70, 0.73, 0.78);
            rough = 0.024;
            vec2 gc = (hit.y < 3.25) ? C1 : C2;
            float rg = length(p.xy - gc);
            vec2 rad = normalize(p.xy - gc + 1e-5);
            float lathe = 0.5 + 0.5 * sin(rg * 155.0);
            float brush = vnoise(vec2(rg * 180.0, 1.7));
            F0 *= 0.93 + 0.10 * brush;
            if (abs(n.z) > 0.7){
                n = normalize(n + vec3(rad.x, rad.y, 0.0) * 0.014 * (lathe - 0.5));
            }
        } else if (hit.y < 4.5){
            // 4: Ejes y pistas de rodamiento (acero rectificado espejo-satinado)
            F0 = vec3(0.84, 0.87, 0.91);
            rough = 0.020;
            float grind = vnoise(vec2(p.z * 160.0, 2.3));
            F0 *= 0.94 + 0.09 * grind;
        } else if (hit.y < 5.5){
            // 5: Bolas de acero cromado espejo
            F0 = vec3(0.93, 0.95, 0.98);
            rough = 0.007;
        } else if (hit.y < 6.5){
            // 6: Jaula de bronce y remaches
            F0 = vec3(0.92, 0.56, 0.18);
            rough = 0.052;
        } else {
            // 7: Bulones Allen y sello O-ring negro
            F0 = vec3(0.13, 0.15, 0.18);
            rough = 0.095;
        }

        float ndv = clamp(dot(n, -d), 0.0, 1.0);
        vec3 F = F0 + (vec3(1.0) - F0) * pow(1.0 - ndv, 5.0);
        col += weight * F0 * (0.024 * ao + 0.068 * light);
        weight *= F * (0.70 + 0.30 * ao);

        vec2 rnd = vec2(hash12(seed + 17.0), hash12(seed + 41.0)) - 0.5;
        vec3 jit = vec3(rnd.x, rnd.y, hash12(seed + 73.0) - 0.5) * 2.0;
        o = p + 0.0022 * n;
        d = normalize(reflect(d, n) + rough * jit);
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

        // Movimiento suave de camara durante los 15 segundos (ease-in / ease-out cosenoidal)
        float u = clamp(gT / 15.0, 0.0, 1.0);
        float s = 0.5 - 0.5 * cos(u * PI);
        float az = mix(-0.46, 0.46, s);
        float el = 0.21 + 0.08 * sin(s * PI);
        float dist = 6.65 - 0.60 * sin(s * PI);

        vec3 target = vec3(0.0, 1.26, 0.02);
        vec3 o = target + vec3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * dist;
        vec3 f = normalize(target - o);
        vec3 rgt = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
        vec3 up  = cross(rgt, f);

        vec2 lens = vec2(hash12(seed + 11.0), hash12(seed + 13.0)) - 0.5;
        o += (rgt * lens.x + up * lens.y) * 0.012;

        vec2 uv = (gl_FragCoord.xy + vec2(hash12(seed + 5.0), hash12(seed + 9.0)) - 0.5 - view.xy * 0.5) / view.y;
        c += trace(o, normalize(f * 1.85 + uv.x * rgt - uv.y * up), seed);
    }
    c /= float(NS);
    // ACES Filmic Tone Mapping + correccion gamma sRGB
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    gl_FragColor = vec4(pow(c, vec3(0.4545)), 1.0);
}
