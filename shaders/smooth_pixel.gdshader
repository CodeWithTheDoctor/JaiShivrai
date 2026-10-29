shader_type canvas_item;
// Crisp pixel art that can sit *between* screen pixels: each texel stays sharp,
// only its 1-screen-pixel edge is blended. Lets slow parallax glide instead of
// stepping one pixel at a time. Requires the CanvasItem's texture filter = Linear.
varying vec4 vcol;
void vertex() {
	vcol = COLOR;            // vertex colour * modulate
}
void fragment() {
	vec2 size = vec2(textureSize(TEXTURE, 0));
	vec2 uv = UV * size;
	vec2 seam = floor(uv + 0.5);
	uv = seam + clamp((uv - seam) / fwidth(uv), -0.5, 0.5);
	COLOR = texture(TEXTURE, uv / size) * vcol;
}
