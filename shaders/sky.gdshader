shader_type canvas_item;
// Smooth dawn sky (no dithering): zenith -> violet -> rose -> gold horizon,
// warm glow and disc around the sun. `progress` blends pre-dawn -> sunrise.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform vec2 sun = vec2(600.0, 196.0);
uniform vec2 size = vec2(960.0, 540.0);

vec3 grad(float y, bool dawn) {
	vec3 top = dawn ? vec3(0.157, 0.125, 0.306) : vec3(0.051, 0.043, 0.129);
	vec3 mid = dawn ? vec3(0.439, 0.251, 0.431) : vec3(0.165, 0.118, 0.290);
	vec3 low = dawn ? vec3(0.886, 0.471, 0.408) : vec3(0.396, 0.220, 0.329);
	vec3 hor = dawn ? vec3(1.0, 0.839, 0.588) : vec3(0.620, 0.353, 0.333);
	float t = clamp(y / 330.0, 0.0, 1.0);
	vec3 c = top * (1.0 - t) * (1.0 - t) + mid * 2.0 * t * (1.0 - t) + low * t * t;
	return mix(c, hor, smoothstep(250.0, 340.0, y));
}

void fragment() {
	vec2 p = UV * size;
	vec3 c = mix(grad(p.y, false), grad(p.y, true), progress);
	float d = length((p - sun) * vec2(1.0, 1.4));
	float g = pow(clamp(1.0 - d / 280.0, 0.0, 1.0), 2.0) * 0.65 * (0.3 + 0.7 * progress);
	c = mix(c, vec3(1.0, 0.878, 0.627), g);
	float sd = length(p - sun);
	c = mix(c, vec3(1.0, 0.957, 0.824), smoothstep(14.0, 12.5, sd));
	COLOR = vec4(c, 1.0);
}
