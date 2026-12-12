precision mediump float;

const int TRAIL_LENGTH = 15;
const float EPS = 1e-4;
const int ITR = 64;
const float PI = acos(-1.0);

uniform float uTime;
uniform vec2 uResolution;
uniform vec2 uPointerTrail[TRAIL_LENGTH];
uniform float uCentersActive;
uniform vec2 uLeagueCenter;
uniform vec2 uSteamCenter;

varying vec2 vTexCoord;

float rnd3D(vec3 p) {
    return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453123);
}

float noise3D(vec3 p) {
    vec3 i = floor(p);
    vec3 f = fract(p);

    float a000 = rnd3D(i); // (0,0,0)
    float a100 = rnd3D(i + vec3(1.0, 0.0, 0.0)); // (1,0,0)
    float a010 = rnd3D(i + vec3(0.0, 1.0, 0.0)); // (0,1,0)
    float a110 = rnd3D(i + vec3(1.0, 1.0, 0.0)); // (1,1,0)
    float a001 = rnd3D(i + vec3(0.0, 0.0, 1.0)); // (0,0,1)
    float a101 = rnd3D(i + vec3(1.0, 0.0, 1.0)); // (1,0,1)
    float a011 = rnd3D(i + vec3(0.0, 1.0, 1.0)); // (0,1,1)
    float a111 = rnd3D(i + vec3(1.0, 1.0, 1.0)); // (1,1,1)

    vec3 u = f * f * (3.0 - 2.0 * f);
    // vec3 u = f*f*f*(f*(f*6.0-15.0)+10.0);

    float k0 = a000;
    float k1 = a100 - a000;
    float k2 = a010 - a000;
    float k3 = a001 - a000;
    float k4 = a000 - a100 - a010 + a110;
    float k5 = a000 - a010 - a001 + a011;
    float k6 = a000 - a100 - a001 + a101;
    float k7 = -a000 + a100 + a010 - a110 + a001 - a101 - a011 + a111;

    return k0 + k1 * u.x + k2 * u.y + k3 *u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z;
}

// Camera
vec3 origin = vec3(0.0, 0.0, 1.0);
vec3 lookAt = vec3(0.0, 0.0, 0.0);
vec3 cDir = normalize(lookAt - origin);
vec3 cUp = vec3(0.0, 1.0, 0.0);
vec3 cSide = cross(cDir, cUp);

float smoothMin(float d1, float d2, float k) {
    float h = exp(-k * d1) + exp(-k * d2);
    return -log(h) / k;
}

vec3 translate(vec3 p, vec3 t) {
    return p - t;
}

float sdSphere(vec3 p, float s)
{
    return length(p) - s;
}

vec2 sphereDistances(vec3 p) {
    vec2 shift = uPointerTrail[0] * vec2(0.13, 0.10);
    vec2 leagueCenter = mix(vec2(-0.45, 0.02) + shift, uLeagueCenter, uCentersActive);
    vec2 steamCenter = mix(vec2(0.45, -0.02) - shift, uSteamCenter, uCentersActive);
    float radius = mix(0.56, 0.42, uCentersActive);
    vec2 between = steamCenter - leagueCenter;
    float separation = length(between);
    vec2 axis = separation > 0.0001 ? between / separation : vec2(1.0, 0.0);
    float stretch = 1.0 + 0.07 * (1.0 - smoothstep(0.75, 1.3, separation));
    vec3 leaguePoint = translate(p, vec3(leagueCenter, 0.0));
    vec3 steamPoint = translate(p, vec3(steamCenter, 0.0));
    leaguePoint.xy -= axis * dot(leaguePoint.xy, axis) * (1.0 - 1.0 / stretch);
    steamPoint.xy -= axis * dot(steamPoint.xy, axis) * (1.0 - 1.0 / stretch);
    return vec2(sdSphere(leaguePoint, radius), sdSphere(steamPoint, radius));
}

float map(vec3 p) {
    vec2 distances = sphereDistances(p);
    return smoothMin(distances.x, distances.y, 7.0);
}

float leagueWeight(vec3 p) {
    vec2 distances = sphereDistances(p);
    float a = exp(-7.0 * distances.x);
    float b = exp(-7.0 * distances.y);
    return a / (a + b);
}

vec3 generateNormal(vec3 p) {
    return normalize(vec3(
            map(p + vec3(EPS, 0.0, 0.0)) - map(p + vec3(-EPS, 0.0, 0.0)),
            map(p + vec3(0.0, EPS, 0.0)) - map(p + vec3(0.0, -EPS, 0.0)),
            map(p + vec3(0.0, 0.0, EPS)) - map(p + vec3(0.0, 0.0, -EPS))
        ));
}

vec3 dropletColor(vec3 normal, vec3 rayDir) {
    vec3 reflectDir = reflect(rayDir, normal);

    float noisePosTime = noise3D(reflectDir * 2.0 + uTime);
    float noiseNegTime = noise3D(reflectDir * 2.0 - uTime);

    vec3 _color0 = vec3(0.1765, 0.1255, 0.2275) * noisePosTime;
    vec3 _color1 = vec3(0.4118, 0.4118, 0.4157) * noiseNegTime;

    float intensity = 2.3;
    vec3 color = (_color0 + _color1) * intensity;

    return color;
}

void main() {
    vec2 p = (gl_FragCoord.xy * 2.0 - uResolution) / min(uResolution.x, uResolution.y);

    // Orthographic Camera
    vec3 ray = origin + cSide * p.x + cUp * p.y;
    vec3 rayDirection = cDir;

    float dist = 0.0;

    for (int i = 0; i < ITR; ++i) {
        dist = map(ray);
        ray += rayDirection * dist;
        if (dist < EPS) break;
    }

    float edgeWidth = 2.0 / min(uResolution.x, uResolution.y);
    if (dist < edgeWidth) {
        vec3 normal = generateNormal(ray);
        vec3 league = vec3(244.0, 86.0, 50.0) / 255.0;
        vec3 steam = vec3(197.0, 237.0, 112.0) / 255.0;
        vec3 base = mix(steam, league, leagueWeight(ray));
        vec3 light = normalize(vec3(-0.45, 0.7, 0.8));
        float diffuse = max(dot(normal, light), 0.0);
        float specular = pow(max(dot(reflect(-light, normal), -rayDirection), 0.0), 32.0);
        float rim = pow(1.0 - max(dot(normal, -rayDirection), 0.0), 3.0);
        vec3 environment = dropletColor(normal, rayDirection);
        vec3 color = base * (0.34 + 0.54 * diffuse + 0.12 * clamp(length(environment), 0.0, 1.0))
            + vec3(1.0, 0.96, 0.88) * (0.35 * specular + 0.13 * rim);
        float coverage = 1.0 - smoothstep(EPS, edgeWidth, max(dist, 0.0));
        gl_FragColor = vec4(color, coverage);
    } else {
        gl_FragColor = vec4(0.0);
    }
}
