require 'json'
OUTD = 'C:/Users/pawlo/AppData/Local/Temp/claude/s/173853589989/scratchpad/skp'
M = 0.0254
$fc = {}
def facecount(d)
  return $fc[d] if $fc.key?(d)
  $fc[d] = 0
  $fc[d] = d.entities.inject(0) { |s, e| s + (e.is_a?(Sketchup::Face) ? 1 : (e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)) ? facecount(e.definition) : 0) }
end
def bb(d, tr)
  b = Geom::BoundingBox.new
  (0..7).each { |i| b.add(d.bounds.corner(i).transform(tr)) }
  [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z].map { |v| (v.to_f * M).round(2) }
end
def walk(ents, tr, depth, vis, path, inv, faces)
  ents.each do |e|
    if e.is_a?(Sketchup::Face)
      next unless vis && e.visible? && e.layer.visible?
      lp = e.outer_loop.vertices.map { |v| q = v.position.transform(tr); [(q.x.to_f * M).round(2), (q.y.to_f * M).round(2), (q.z.to_f * M).round(2)] }
      n = e.normal.transform(tr); m = (e.material ? e.material.display_name : nil)
      faces << [path, e.layer.name, m, (n.length > 0 ? (n.z / n.length).round(2) : 0), lp]
    elsif e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
      d = e.definition; t = tr * e.transformation; v = vis && e.visible? && e.layer.visible?
      fcnt = facecount(d); id = inv.size
      inv << { id: id, parent: path, depth: depth, name: e.name, defn: d.name, layer: e.layer.name, vis: v, faces: fcnt, bb: bb(d, t), mat: (e.material ? e.material.display_name : nil) }
      next if depth > 7 || fcnt > 6000 && depth > 3
      walk(d.entities, t, depth + 1, v, id, inv, faces) if v
    end
  end
end
$tries = 0
$t = UI.start_timer(3, true) do
  $tries += 1
  md = Sketchup.active_model
  if md && md.path.to_s.downcase.include?('kopia')
    UI.stop_timer($t)
    begin
      inv = []; faces = []
      walk(md.entities, Geom::Transformation.new, 0, true, -1, inv, faces)
      geo = md.georeferenced? ? md.get_attribute('GeoReference', 'Latitude').to_s + ',' + md.get_attribute('GeoReference', 'Longitude').to_s : nil
      File.open(OUTD + '/inv.json', 'w:UTF-8') { |f| f.write(JSON.generate({ geo: geo, north: md.shadow_info['NorthAngle'], layers: md.layers.map { |l| [l.name, l.visible?] }, pages: md.pages.map(&:name), inv: inv })) }
      File.open(OUTD + '/faces.json', 'w:UTF-8') { |f| f.write(JSON.generate(faces)) }
      File.write(OUTD + '/done.txt', "ok #{inv.size} #{faces.size}")
    rescue Exception => ex
      File.write(OUTD + '/done.txt', "ERR #{ex.message} #{ex.backtrace.first(4)}")
    end
    Sketchup.quit
  end
end
