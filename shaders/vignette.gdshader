shader_type canvas_item;
// Soft cinematic vignette.
uniform float strength = 0.55;
void fragment() {
	vec2 q = (UV - 0.5) * vec2(1.0, 0.8);
	float v = smoothstep(0.38, 0.78, length(q)) * strength;
	COLOR = vec4(0.03, 0.02, 0.06, v);
}
