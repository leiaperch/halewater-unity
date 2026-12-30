Shader "Halewater/Etincelle"
{
    // Etincelles qui montent du foyer. Sommet = depart, uv coin ; rouge, vert, bleu : graines.
    Properties { _Vie ("Duree", Float) = 1.7 _Monte ("Hauteur", Float) = .95 _Taille ("Taille", Float) = .0035 _Force ("Eclat", Float) = 16 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+11" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Vie, _Monte, _Taille, _Force; CBUFFER_END
            struct I { float4 p : SV_POSITION; float2 uv : TEXCOORD0; half a : TEXCOORD1; };
            float3 Ou(float3 p, half4 c, float a) { float y = _Monte * (.4 + .6 * c.b) * a; return p + float3(.10 * sin(c.r * 40 + a * 5) * a + (c.g - .5) * .3 * a, y, .10 * cos(c.g * 50 + a * 4) * a + (c.r - .5) * .3 * a); }
            I V(float4 p : POSITION, float2 uv : TEXCOORD0, half4 c : COLOR)
            {
                I o; float cycle = _Time.y / (_Vie * (.7 + c.b * .8)) + c.r * 9, a = frac(cycle); float3 w = TransformObjectToWorld(p.xyz), s = Ou(w, c, a), d = Ou(w, c, a + .02) - s; float3 v = normalize(_WorldSpaceCameraPos - s), l = normalize(cross(v, d));
                half rare = Hasard(float2(floor(cycle), c.g * 91)) > .55h; s += l * ((uv.x - .5) * 2 * _Taille) + normalize(d) * ((uv.y - .5) * 2 * _Taille * 2.6); o.p = TransformWorldToHClip(s); o.uv = uv * 2 - 1; o.a = rare * (1 - a) * (1 - a) * smoothstep(0, .06, a); return o;
            }
            half4 F(I i) : SV_Target { half r = saturate(1 - dot(i.uv, i.uv)); return half4(half3(1, .42, .09) * (_Force * r * r * i.a), 0); }
            ENDHLSL
        }
    }
}
