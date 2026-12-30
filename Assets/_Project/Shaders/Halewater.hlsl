#ifndef HALEWATER_INCLUS
#define HALEWATER_INCLUS
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

// Pose par Ambiance.cs.
half4 _HJour;            // rgb gain de la lumiere cuite du ciel, w pluie recente (0 a 1)
half4 _HLampes;          // rgb couleur des flammes, w gain de leur lumiere cuite
half4 _HBrume;           // rgb couleur, w densite
half4 _HBrumeSoleil;     // rgb couleur vers le soleil, w hauteur caracteristique
float4 _HFeux[12];       // xyz flamme, w force
float _HFeuxNombre;
float4 _HBoite, _HBoiteMin, _HBoiteMax; // rue photographiee : centre du cliche et volume de projection
half4 _HReflets;         // x gain
float4 _HSoleilDir;      // xyz vers le soleil
TEXTURECUBE(_HRue); SAMPLER(sampler_HRue); float4 _HRue_HDR;
// Piece ou se trouve l'oeil : son propre cliche, son volume (w du centre : 1 si une piece est chargee) et sa porte (w : gain du jour a l'interieur).
TEXTURECUBE(_HPiece); float4 _HPieceCentre, _HPieceMin, _HPieceMax, _HPiecePorte;
TEXTURE2D(_HBruit); SAMPLER(sampler_HBruit);
half _HPeint;            // part du rendu peint dans les matieres, 0 a 1

// Ombre du soleil sur le decor immobile, posee par OmbreFixe.cs : trois finesses selon la distance a l'oeil (w de la portee : 1 si les cartes existent).
TEXTURE2D_SHADOW(_HFixe0); TEXTURE2D_SHADOW(_HFixe1); TEXTURE2D_SHADOW(_HFixe2);
float4x4 _HFixeVers[3]; float4 _HFixeTaille0, _HFixeTaille1, _HFixeTaille2, _HFixePortee;

half LireFixe(TEXTURE2D_SHADOW_PARAM(carte, lecteur), float4 taille, float3 q)
{
    if (any(q.xy <= 0) || any(q.xy >= 1) || q.z <= 0 || q.z >= 1) return 1;
    real poids[16]; real2 lieu[16]; SampleShadow_ComputeSamples_Tent_7x7(taille, q.xy, poids, lieu);
    half o = 0; for (int i = 0; i < 16; i++) o += poids[i] * SAMPLE_TEXTURE2D_SHADOW(carte, lecteur, float3(lieu[i], q.z)); return o;
}

// Ombre recalculee des habitants, combinee a celle du decor.
half OmbreSoleil(half vive, float3 ws)
{
    if (_HFixePortee.w < .5) return vive;
    float d = distance(ws, _WorldSpaceCameraPos);
    if (d < _HFixePortee.x) return min(vive, LireFixe(TEXTURE2D_SHADOW_ARGS(_HFixe0, sampler_LinearClampCompare), _HFixeTaille0, mul(_HFixeVers[0], float4(ws, 1)).xyz));
    if (d < _HFixePortee.y) return min(vive, LireFixe(TEXTURE2D_SHADOW_ARGS(_HFixe1, sampler_LinearClampCompare), _HFixeTaille1, mul(_HFixeVers[1], float4(ws, 1)).xyz));
    return min(vive, LireFixe(TEXTURE2D_SHADOW_ARGS(_HFixe2, sampler_LinearClampCompare), _HFixeTaille2, mul(_HFixeVers[2], float4(ws, 1)).xyz));
}

half Lum(half3 c) { return dot(c, half3(.2126, .7152, .0722)); }
half Hasard(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
half Battement(float graine) { float t = _Time.y; return 1 + .07h * sin(t * 7.3 + graine * 9) * sin(t * 3.1 + graine * 5) + .04h * sin(t * 13.7 + graine * 3); }

// Repere tangent deduit des derivees : les maillages n'ont pas de tangentes.
half3 NormaleDetail(half3 n, half3 t, float3 p, float2 uv)
{
    float3 dx = ddx(p), dy = ddy(p); float2 ux = ddx(uv), uy = ddy(uv);
    float3 a = cross(dy, n), b = cross(n, dx); float3 T = a * ux.x + b * uy.x, B = a * ux.y + b * uy.y;
    float s = dot(cross(dx, dy), n) < 0 ? -1 : 1; float k = s * rsqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
    return normalize(half3(T * k * t.x + B * k * t.y + n * t.z));
}

bool Dedans(float3 ws) { return _HPieceCentre.w > 0 && all(ws > _HPieceMin.xyz - .12) && all(ws < _HPieceMax.xyz + .12); }

half3 Brume(half3 c, float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float d = length(v); half3 dir = v / max(d, .001); float H = _HBrumeSoleil.w;
    float x = clamp(v.y / H, -8, 8); float haut = abs(x) < .001 ? 1 : (1 - exp(-x)) / x; float f = 1 - exp(-_HBrume.w * d * saturate(exp(-_WorldSpaceCameraPos.y / H)) * max(haut, .02)); if (Dedans(ws)) f *= .2;
    half s = saturate(dot(dir, _HSoleilDir.xyz)); half s2 = s * s; return lerp(c, lerp(_HBrume.rgb, _HBrumeSoleil.rgb, s2 * s2 * .65h + .35h * pow(s, 24)), f);
}

// Dans une piece, l'oeil s'habitue : les abords du feu se tassent, les coins remontent.
half Lueurs(half a) { return .84h * pow(max(a, 1e-4h), .72h); }

half3 Rue(half3 r, float3 ws, half rug)
{
    if (Dedans(ws))
    {
        float3 a = (_HPieceMax.xyz + .13 - ws) / r, b = (_HPieceMin.xyz - .13 - ws) / r, m = max(a, b); float3 q = ws + r * min(m.x, min(m.y, m.z)) - _HPieceCentre.xyz;
        return SAMPLE_TEXTURECUBE_LOD(_HPiece, sampler_HRue, q, rug * (1.7h - .7h * rug) * 6).rgb * _HReflets.x;
    }
    float3 a = (_HBoiteMax.xyz - ws) / r, b = (_HBoiteMin.xyz - ws) / r, m = max(a, b); float t = max(min(m.x, min(m.y, m.z)), 0); float3 q = ws + r * t - _HBoite.xyz, o = max(max(_HBoiteMin.xyz - ws, ws - _HBoiteMax.xyz), 0); q = lerp(q, r * 12, saturate(max(o.x, max(o.y, o.z)) * .5));
    half lod = rug * (1.7h - .7h * rug) * 6; return DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(_HRue, sampler_HRue, q, lod), _HRue_HDR) * _HReflets.x;
}

half GGX(half nh, half a) { half a2 = a * a, d = nh * nh * (a2 - 1) + 1.00001h; return a2 / (d * d); }

struct Matiere { half3 alb; half3 n, ng; half rug, metal, ao, lisere; };

// cuit : lumiere rangee dans les sommets, rgb ciel et rebonds, a flammes ; ciel : part de ciel visible ; soleil : son ombre cuite, qui prend le relais au loin.
half3 Eclaire(Matiere m, float3 ws, half4 cuit, half ciel, half soleil)
{
    half3 v = normalize(_WorldSpaceCameraPos - ws); Light l = GetMainLight(TransformWorldToShadowCoord(ws)); half ombre = lerp(OmbreSoleil(l.shadowAttenuation, ws), soleil, GetMainLightShadowFade(ws));
    // Le relief fin reprend la direction dominante de la lumiere cuite : le ciel ouvert, tire vers le couchant.
    half dedans = Dedans(ws); if (dedans > 0) { cuit.rgb *= _HPiecePorte.w; cuit.rgb /= 1 + .45h * max(cuit.r, max(cuit.g, cuit.b)); cuit.a = Lueurs(cuit.a) * (Battement(0) * .5h + .5h); }
    half3 dom = dedans > 0 ? normalize(_HPiecePorte.xyz - ws) : normalize(half3(0, 1, 0) + .7h * _HSoleilDir.xyz); half rel = (1.15h + dot(m.n, dom)) / (1.15h + dot(m.ng, dom));
    // Peinture : a l'interieur, la lumiere du jour tire vers le bleu et s'oppose aux flammes.
    half3 froid = dedans > 0 ? lerp(1, half3(.9h, 1.01h, 1.24h), _HPeint) : 1; half3 jour = cuit.rgb * _HJour.rgb * froid * (rel * m.ao), diff = jour; half nl = saturate(dot(m.n, l.direction)); diff += l.color * (nl * ombre);
    half nv = saturate(dot(m.n, v)); half3 f0 = lerp(.04h, m.alb, m.metal); half a = max(m.rug * m.rug, .012h), g = 1 / (4 * max(.06h, lerp(nv, 1, a)));
    half3 h = normalize(l.direction + v); half3 F = f0 + (1 - f0) * pow(1 - saturate(dot(v, h)), 5); half3 spec = F * (min(GGX(saturate(dot(m.n, h)), a), 60) * g * nl * ombre) * l.color;
    half3 flammes = 0; half vue = smoothstep(.0015h, .03h, cuit.a);
    for (int i = 0; i < (int)_HFeuxNombre; i++)
    {
        float3 d = _HFeux[i].xyz - ws; float d2 = dot(d, d); if (d2 > 110) continue;
        half3 ld = d * rsqrt(d2), hh = normalize(ld + v); half k = _HFeux[i].w * Battement(i) * saturate(1 - d2 / 110) / (1 + d2 * 3.2); half nl2 = saturate(dot(m.n, ld)); half al = max(a, .03h);
        flammes += (f0 + (1 - f0) * pow(1 - saturate(dot(v, hh)), 5)) * (min(GGX(saturate(dot(m.n, hh)), al), 30) * g * nl2 * k);
        diff += _HLampes.rgb * (_HLampes.w * cuit.a * .55h * (saturate(dot(m.n, ld)) - saturate(dot(m.ng, ld))) * k * 2);
    }
    // Peinture : pres du feu la lumiere est orange, plus loin elle tourne au brun violet, a force egale.
    half3 loin = _HLampes.rgb; if (dedans > 0) loin = lerp(loin, half3(.80h, .64h, .60h) * (Lum(loin) / .673h), _HPeint * .85h * (1 - smoothstep(.2h, 1.1h, cuit.a * _HLampes.w)));
    diff = max(diff, 0) + loin * (_HLampes.w * cuit.a * m.ao); spec += flammes * _HLampes.rgb * (vue * _HLampes.w * .5h);
    half3 r = reflect(-v, m.n); r = normalize(lerp(r, m.n, m.rug * m.rug * .5h)); half3 Fr = f0 + (max(1 - m.rug, f0) - f0) * pow(1 - nv, 5);
    half occ = (dedans > 0 ? .3h + .7h * saturate(Lum(cuit.rgb) * 9 + cuit.a * 14) : saturate(ciel * 2.2h + .12h)) * m.ao * saturate(1 + dot(r, m.ng) * 2); spec += Rue(r, ws, m.rug) * Fr * occ;
    half contre = pow(1 - nv, 3) * saturate(dot(-v, l.direction)); diff += l.color * (contre * m.lisere * ombre);
    return m.alb * (1 - m.metal) * diff + spec;
}
#endif
