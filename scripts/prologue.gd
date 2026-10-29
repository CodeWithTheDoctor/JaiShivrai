extends Node2D
## Prologue look test (30 s): a Sahyadri valley at dawn.
## Everything is assembled here so timings are easy to tweak in one place.

const SHOT := 30.0
const PAN := 200.0                 # how far the camera travels (art px)
const SIZE := Vector2(960, 540)

# [start, end, text]
const SUBTITLES := [
	[3.0, 10.0, "Long ago, the land of Bharat stretched from the snows\nof the Himalaya to the southern seas."],
	[10.6, 17.5, "Its rivers fed a thousand villages...\nand its mountains stood guard over them."],
]
const NARRATION_PATH := "res://audio/narration_01.mp3"   # drop the ElevenLabs clip here

var t := 0.0
var layers := []                   # [node, parallax factor]
var mists := []                    # [sprite, drift speed px/s, factor]
var points: Dictionary
var sky_mat: ShaderMaterial
var rays: Sprite2D
var subtitle: Label
var title: Sprite2D
var tint_layers := []
var birds: Node2D
var started := false
var capture_dir := ""
var capture_times := [1.0, 6.0, 12.0, 18.0, 24.0, 29.5]


func _ready() -> void:
	points = JSON.parse_string(FileAccess.get_file_as_string("res://assets/valley/points.json"))

	# Sky (does not pan)
	var sky := ColorRect.new()
	sky.size = SIZE
	sky_mat = ShaderMaterial.new()
	sky_mat.shader = load("res://shaders/sky.gdshader")
	sky.material = sky_mat
	add_child(sky)

	rays = Sprite2D.new()
	rays.texture = load("res://assets/valley/rays.png")
	rays.centered = false
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	rays.material = add
	rays.modulate.a = 0.0

	var c_hi := _layer("clouds_hi", 0.03, 3.0)
	var r0 := _layer("range0", 0.04)
	var r1 := _layer("range1", 0.08)
	var c_lo := _layer("clouds_lo", 0.12, 1.5)
	birds = _make_birds()
	add_child(birds)
	var r2 := _layer("range2", 0.14)
	add_child(rays)
	var hero := _layer("hero", 0.25)
	var fp: Array = points.falls
	_anim_sprite(hero, "falls", int(fp[2]), int(fp[3]), 9.0, Vector2(fp[0], fp[1]))
	_anim_sprite(hero, "flag", 18, 4, 8.0, Vector2(points.flag[0], points.flag[1]))
	_mist(292, 0.3, 5.0, 0.55)
	var sid := _layer("sides", 0.38)
	var val := _layer("valley", 0.5)
	var vil := _layer("village", 0.5)
	_anim_sprite(vil, "flag", 18, 4, 7.0, Vector2(points.temple_flag[0], points.temple_flag[1] - 13))
	for sm in points.smoke:
		vil.add_child(_smoke(Vector2(sm[0], sm[1])))
	_mist(338, 0.45, -7.0, 0.25)
	var fgl := _layer("foreground", 1.0)
	tint_layers = [c_hi, r0, r1, c_lo, r2, hero, sid, val, vil, fgl]

	var vig := ColorRect.new()
	vig.size = SIZE
	var vm := ShaderMaterial.new()
	vm.shader = load("res://shaders/vignette.gdshader")
	vig.material = vm
	add_child(vig)

	_make_text()
	_start_audio()
	# Dev: `-- --capture=<dir>` saves frames at capture_times, then quits.
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture="):
			capture_dir = arg.trim_prefix("--capture=")
	_update(0.0)


func _process(delta: float) -> void:
	t = minf(t + delta, SHOT)
	_update(delta)
	if capture_dir != "" and not capture_times.is_empty() and t >= capture_times[0]:
		var at: float = capture_times.pop_front()
		get_viewport().get_texture().get_image().save_png(capture_dir.path_join("t%04.1f.png" % at))
		if capture_times.is_empty():
			get_tree().quit()


func _update(delta: float) -> void:
	var pan := PAN * smoothstep(0.0, 1.0, t / SHOT)
	for l in layers:
		l[0].position.x = -pan * l[1] - t * l[2]          # clouds also drift on their own
	for m in mists:
		var spr: Sprite2D = m[0]
		spr.region_rect.position.x = fposmod(spr.region_rect.position.x + m[1] * delta, 1200.0)
		spr.position.x = -pan * m[2]

	# Dawn: sky warms, sun rises from behind the fort, the land comes out of shadow.
	var dawn := smoothstep(0.0, 20.0, t)
	sky_mat.set_shader_parameter("progress", dawn)
	var sun := Vector2(600.0, lerpf(262.0, 192.0, smoothstep(0.0, 22.0, t)))
	sky_mat.set_shader_parameter("sun", sun)
	rays.position = sun - Vector2(480, 260)
	rays.modulate.a = smoothstep(9.0, 21.0, t) * (0.85 + 0.15 * sin(t * 0.9))
	var night := Color(0.40, 0.40, 0.62)
	for l in tint_layers:
		l.modulate = night.lerp(Color.WHITE, dawn)

	# Text
	var line := ""
	var a := 0.0
	for s in SUBTITLES:
		if t >= s[0] and t <= s[1]:
			line = s[2]
			a = minf(smoothstep(s[0], s[0] + 0.6, t), 1.0 - smoothstep(s[1] - 0.6, s[1], t))
	subtitle.text = line
	subtitle.modulate.a = a
	title.modulate.a = smoothstep(21.0, 24.0, t)
	title.position.y = -20.0 + 6.0 * (1.0 - smoothstep(21.0, 25.0, t))


var smooth_mat: ShaderMaterial


func _smooth(ci: CanvasItem) -> void:
	# sub-pixel smooth movement for pixel art (see shaders/smooth_pixel.gdshader)
	if smooth_mat == null:
		smooth_mat = ShaderMaterial.new()
		smooth_mat.shader = load("res://shaders/smooth_pixel.gdshader")
	ci.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	ci.material = smooth_mat


func _layer(name: String, factor: float, drift := 0.0) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load("res://assets/valley/%s.png" % name)
	s.centered = false
	_smooth(s)
	add_child(s)
	layers.append([s, factor, drift])
	return s


func _mist(y: float, factor: float, speed: float, alpha: float) -> void:
	var s := Sprite2D.new()
	s.texture = load("res://assets/valley/mist.png")
	s.centered = false
	s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	s.region_enabled = true
	s.region_rect = Rect2(0, 0, 1200, 120)
	s.position.y = y
	s.modulate.a = alpha
	add_child(s)
	mists.append([s, speed, factor])


func _anim_sprite(parent: Node, name: String, fw: int, frames_n: int, fps: float, pos: Vector2) -> AnimatedSprite2D:
	var tex: Texture2D = load("res://assets/valley/%s.png" % name)
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", fps)
	for i in frames_n:
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * fw, 0, fw, tex.get_height())
		frames.add_frame("default", at)
	var a := AnimatedSprite2D.new()
	a.sprite_frames = frames
	a.centered = false
	_smooth(a)
	a.position = pos
	a.play()
	parent.add_child(a)
	return a


func _smoke(pos: Vector2) -> CPUParticles2D:
	var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	var p := CPUParticles2D.new()
	p.texture = ImageTexture.create_from_image(img)
	p.position = pos
	p.amount = 18
	p.lifetime = 5.0
	p.preprocess = 5.0
	p.direction = Vector2(0, -1)
	p.spread = 8.0
	p.initial_velocity_min = 4.0
	p.initial_velocity_max = 7.0
	p.gravity = Vector2(2.5, -1.0)
	p.scale_amount_min = 1.0
	p.scale_amount_max = 2.0
	var g := Gradient.new()
	g.set_color(0, Color(0.92, 0.88, 0.86, 0.75))
	g.set_color(1, Color(0.85, 0.82, 0.86, 0.0))
	p.color_ramp = g
	return p


func _make_birds() -> Node2D:
	var flock := Node2D.new()
	var tex: Texture2D = load("res://assets/valley/bird.png")
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", 5.0)
	for i in 2:
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * 9, 0, 9, 5)
		frames.add_frame("default", at)
	var offsets := [Vector2(0, 0), Vector2(-14, 7), Vector2(-28, 12), Vector2(-13, -7), Vector2(-27, -11), Vector2(-42, 17), Vector2(-40, -15)]
	for o in offsets:
		var b := AnimatedSprite2D.new()
		b.sprite_frames = frames
		b.position = o
		b.frame = randi() % 2
		b.speed_scale = randf_range(0.8, 1.2)
		b.play()
		flock.add_child(b)
	flock.position = Vector2(-80, 150)
	var tw := create_tween()
	tw.tween_interval(5.0)
	tw.tween_property(flock, "position", Vector2(1040, 104), 22.0)
	return flock


func _make_text() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var eczar: FontVariation = FontVariation.new()
	eczar.base_font = load("res://assets/fonts/Eczar.ttf")
	eczar.variation_opentype = {"wght": 600}
	subtitle = Label.new()
	subtitle.add_theme_font_override("font", eczar)
	subtitle.add_theme_font_size_override("font_size", 19)
	subtitle.add_theme_color_override("font_color", Color(1.0, 0.94, 0.82))
	subtitle.add_theme_color_override("font_outline_color", Color(0.08, 0.03, 0.05))
	subtitle.add_theme_constant_override("outline_size", 6)
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.position = Vector2(0, 448)
	subtitle.size = Vector2(960, 60)
	layer.add_child(subtitle)

	title = Sprite2D.new()
	title.texture = load("res://assets/ui/title.png")
	title.centered = false
	title.position = Vector2(160, 40)
	title.modulate.a = 0.0
	_smooth(title)          # glide while it rises in, instead of stepping a pixel at a time
	layer.add_child(title)


func _start_audio() -> void:
	var amb := AudioStreamPlayer.new()
	var s: AudioStreamMP3 = load("res://audio/dawn_ambience.mp3")
	s.loop = true
	amb.stream = s
	amb.volume_db = -40.0
	add_child(amb)
	amb.play()
	create_tween().tween_property(amb, "volume_db", -9.0, 3.0)   # quieter: water was too loud
	if ResourceLoader.exists(NARRATION_PATH):
		var n := AudioStreamPlayer.new()
		n.stream = load(NARRATION_PATH)
		add_child(n)
		get_tree().create_timer(3.0).timeout.connect(n.play)
