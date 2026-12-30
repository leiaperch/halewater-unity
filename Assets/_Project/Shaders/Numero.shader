// Rang de l'objet ecrit en couleur, pour relever depuis l'editeur ce qui se voit d'un point.
Shader "Hidden/Halewater/Numero"
{
    Properties { _Face ("Faces cachees", Float) = 2 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull [_Face] ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 _Numero;
            float4 V(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            float4 F() : SV_Target { return _Numero; }
            ENDHLSL
        }
    }
}
