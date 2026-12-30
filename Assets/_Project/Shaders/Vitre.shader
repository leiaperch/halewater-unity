Shader "Halewater/Vitre"
{
    // Vitrail a mailles de plomb. uv en metres ; sommets : r lumiere du dedans, g numero de la croisee, b sa largeur sur 3.
    Properties { _Maille ("Maille du plomb, en metres", Vector) = (.105,.135,0,0) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Maille; CBUFFER_END
            struct A { float4 p : POSITION; half3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; };
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; float2 uv : TEXCOORD2; half4 c : TEXCOORD3; };
            I V(A i) { I o; o.ws = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); o.p = TransformWorldToHClip(o.ws); o.uv = i.uv; o.c = i.c; return o; }
            half4 F(I i) : SV_Target
            {
                half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws); half3 dr = normalize(cross(half3(0, 1, 0), n)); half num = i.c.g; float2 q = i.uv / _Maille.xy;
                if (num > .5h) q = float2(q.x + q.y * .78, q.x - q.y * .78) * .72;   // losanges sur une croisee sur deux
                float2 cel = floor(q), f = frac(q); float2 e = min(f, 1 - f), px = fwidth(q); half plomb = 1 - smoothstep(.034, .034 + max(px.x, .02), min(e.x, e.y)); plomb *= saturate(1.4 - max(px.x, px.y) * 2.2) + .25h * step(.6, max(px.x, px.y));
                half2 dev = half2(Hasard(cel + num * 91), Hasard(cel.yx + num * 57)) - .5h; half onde = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.uv * 1.6 + num).r - .5h; half3 nn = normalize(n + dr * (dev.x * .07h + onde * .09h) + half3(0, 1, 0) * (dev.y * .07h + onde * .06h));
                // Piece derriere la vitre : fond, plafond et une flamme posee pres du mur.
                half3 d = -v; float zc = max(-dot(d, n), .08); float2 pas = float2(dot(d, dr), d.y) / zc; float larg = max(i.c.b * 3, .3); float2 fond = i.uv + pas * 1.7; float2 fl = float2(larg * (.25 + .5 * frac(num * 7.3)), .55 + .3 * frac(num * 3.7));
                float2 e2 = fond - fl; half halo = 1 / (1 + dot(e2, e2) * 2.2); half poutre = .62h + .38h * smoothstep(.05, .2, abs(frac(fond.x * 1.3 + num) - .5)); half plafond = lerp(.35h, 1, smoothstep(2.2, 1.2, fond.y));
                float2 vif = i.uv + pas * .9 - fl; half flam = exp(-dot(vif * float2(26, 13), vif * float2(26, 13))) * 14; half3 dedans = _HLampes.rgb * ((halo * poutre * plafond + .06h) * .85h + flam);
                half ri = frac(num * 13.7); if (ri > .52h) { half pli = .55h + .45h * sin(i.uv.x * 74 + 5 * sin(i.uv.x * 13 + num * 9)); half bord = smoothstep(.22h, .3h, abs(i.uv.x / larg - .5h)); half2 ec = i.uv - fl; dedans = lerp(dedans, _HLampes.rgb * half3(.95, .8, .62) * (.32h + .3h * pli) * (1.6h / (1 + dot(ec, ec) * 3)), bord * .92h); }
                half feu = i.c.r * Battement(num * 40); half3 teinte = lerp(half3(.86, .94, .8), half3(.98, .9, .68), Hasard(cel + num * 17)) * (.72h + .3h * Hasard(cel + num * 33) + onde * .5h); half3 c = (dedans * feu * 1.5h + half3(.006, .007, .008)) * teinte;
                half nv = saturate(dot(nn, v)); half F = .045h + .955h * pow(1 - nv, 5); c = c * (1 - F) + Rue(reflect(-v, nn), i.ws, .04h) * F; Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); l.shadowAttenuation = OmbreSoleil(l.shadowAttenuation, i.ws); half3 h = normalize(l.direction + v); c += l.color * (l.shadowAttenuation * min(GGX(saturate(dot(nn, h)), .02h), 90) * F * .25h);
                half3 pb = half3(.035, .036, .038) * (Rue(n, i.ws, .8h) * 1.5h + l.color * (l.shadowAttenuation * saturate(dot(n, l.direction))) + _HLampes.rgb * .02h); c = lerp(c, pb, saturate(plomb)); return half4(Brume(c, i.ws), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            float4 V(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half F(float4 p : SV_POSITION) : SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
