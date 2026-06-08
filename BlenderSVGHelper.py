import os
import bpy

#本服务由超星学习通提供
class SafeBatchProcessor(bpy.types.Operator):
    bl_idname = "object.safe_batch_process"
    bl_label = "批量处理"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # 保存对象名称而不是引用
        mesh_names = [obj.name for obj in context.selected_objects if obj.type == 'MESH']

        if not mesh_names:
            self.report({'WARNING'}, "没有选择网格")
            return {'CANCELLED'}

        success = 0

        for obj_name in mesh_names:
            # 检查对象是否还存在
            if obj_name not in bpy.data.objects:
                continue

            obj = bpy.data.objects[obj_name]

            try:
                # 1. 处理父级
                if obj.parent:
                    parent_name = obj.parent.name

                    # 清空父级
                    bpy.ops.object.select_all(action='DESELECT')
                    obj.select_set(True)
                    bpy.context.view_layer.objects.active = obj
                    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')

                    # 删除空物体
                    if parent_name in bpy.data.objects:
                        parent = bpy.data.objects[parent_name]
                        if parent.type == 'EMPTY' and len(parent.children) == 0:
                            try:
                                bpy.data.objects.remove(parent)
                            except:
                                pass  # 忽略删除错误

                # 2. 删除材质
                if obj.data:
                    obj.data.materials.clear()

                # 3. UV展开
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj

                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
                bpy.ops.object.mode_set(mode='OBJECT')

                success += 1

            except Exception as e:
                print(f"处理失败 {obj_name}: {e}")

        # 恢复选择
        bpy.ops.object.select_all(action='DESELECT')
        for name in mesh_names:
            if name in bpy.data.objects:
                bpy.data.objects[name].select_set(True)

        self.report({'INFO'}, f"完成: {success}个对象")
        return {'FINISHED'}


class ExportSVGOperator(bpy.types.Operator):
    bl_idname = "object.export_svg"
    bl_label = "导出SVG"
    bl_options = {'REGISTER', 'UNDO'}

    base_path: bpy.props.StringProperty(
        name="基础路径",
        default=r"C:\\Users\\Admin\\PyCharmMiscProject\\blender_script\\",
        description="SVG和TXT文件保存的基础路径"
    )

    def execute(self, context):
        # 改成获取所有选中的物体
        objs = bpy.context.selected_objects
        if not objs:
            self.report({'WARNING'}, "没有选中的物体")
            return {'CANCELLED'}

        success_count = 0

        # 添加循环处理每个物体
        for obj in objs:
            try:
                # 获取物体尺寸（你的原代码）
                bbox = obj.bound_box
                min_co = [min(v[i] for v in bbox) for i in range(3)]
                max_co = [max(v[i] for v in bbox) for i in range(3)]

                x1 = max_co[0] - min_co[0]  # 长
                y1 = max_co[1] - min_co[1]
                z1 = max_co[2] - min_co[2]  # 高

                Ai_value = 2.834666666666667

                x = x1 * Ai_value
                y = y1 * Ai_value
                z = z1 * Ai_value

                # 创建完整路径
                base_dir = self.base_path
                if not base_dir.endswith("\\"):
                    base_dir += "\\"

                svg_path = os.path.join(base_dir, f"{obj.name}.svg")

                # 构建SVG内容（你的原代码）
                if int(x1) == int(y1):
                    svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg id="_图层_2" data-name="图层 2" xmlns="http://www.w3.org/2000/svg" 
     width="{x * 3.14 + 4}mm" 
     height="{z + 4}mm" 
     viewBox="0 0 {x * 3.14 + 4} {z + 4}">
  <defs>
    <style>
      .cls-1 {{
        fill: none;
        stroke: #000;
        stroke-miterlimit: 10;
        stroke-width: 2px;
      }}
    </style>
  </defs>
  <g id="_图层_1-2" data-name="图层 1">
    <rect class="cls-1" x="1" y="1" width="{x * 3.14}" height="{z}"/>
  </g>
</svg>'''
                elif int(x) == 0:
                    svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg id="_图层_2" data-name="图层 2" xmlns="http://www.w3.org/2000/svg" 
     width="{y + 4}mm" 
     height="{z + 4}mm" 
     viewBox="0 0 {y + 4} {z + 4}">
  <defs>
    <style>
      .cls-1 {{
        fill: none;
        stroke: #000;
        stroke-miterlimit: 10;
        stroke-width: 2px;
      }}
    </style>
  </defs>
  <g id="_图层_1-2" data-name="图层 1">
    <rect class="cls-1" x="1" y="1" width="{y}" height="{z}"/>
  </g>
</svg>'''
                else:
                    svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg id="_图层_2" data-name="图层 2" xmlns="http://www.w3.org/2000/svg" 
     width="{x + 4}mm" 
     height="{z + 4}mm" 
     viewBox="0 0 {x + 4} {z + 4}">
  <defs>
    <style>
      .cls-1 {{
        fill: none;
        stroke: #000;
        stroke-miterlimit: 10;
        stroke-width: 2px;
      }}
    </style>
  </defs>
  <g id="_图层_1-2" data-name="图层 1">
    <rect class="cls-1" x="1" y="1" width="{x}" height="{z}"/>
  </g>
</svg>'''

                # 保存SVG
                with open(svg_path, 'w', encoding='utf-8') as f:
                    f.write(svg_content)

                print(f"已导出: {obj.name} -> {svg_path}")
                success_count += 1

            except Exception as e:
                print(f"导出失败 {obj.name}: {e}")

        # 最后报告结果
        self.report({'INFO'}, f"导出完成: {success_count}个文件")
        return {'FINISHED'}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)


class ExportSVGOutlineOperator(bpy.types.Operator):
    """导出3D模型轮廓为SVG路径（带3mm物理边距）"""
    bl_idname = "object.export_svg_outline"
    bl_label = "导出SVG轮廓"
    bl_options = {'REGISTER', 'UNDO'}

    base_path: bpy.props.StringProperty(
        name="基础路径",
        default=r"C:\\Users\\Admin\\PyCharmMiscProject\\blender_script\\",
        description="SVG文件保存的基础路径"
    )

    target_scale: bpy.props.FloatProperty(
        name="缩放比例",
        default=100 / 36.19562243502052,
        min=0.001,
        max=1000.0,
        description="坐标缩放比例"
    )

    physical_margin_mm: bpy.props.FloatProperty(
        name="物理边距(mm)",
        default=8.0,
        min=0.0,
        max=50.0,
        step=10,
        description="物理边距大小（毫米）"
    )

    stroke_width: bpy.props.FloatProperty(
        name="线宽",
        default=2.0,
        min=0.1,
        max=10.0,
        description="SVG路径线宽"
    )

    export_separately: bpy.props.BoolProperty(
        name="分别导出",
        default=False,
        description="为每个物体分别导出SVG文件"
    )

    def execute(self, context):
        so = context.selected_objects
        if not so:
            self.report({'WARNING'}, "没有选中的物体")
            return {'CANCELLED'}

        # 确保路径存在
        base_dir = self.base_path
        if not base_dir.endswith("\\"):
            base_dir += "\\"

        target_scale = self.target_scale

        # 计算物理边距对应的SVG单位
        margin = self.physical_margin_mm * target_scale / 2.834666666666667

        if self.export_separately:
            # 分别导出每个物体
            success_count = 0
            for obj in so:
                if obj.type != 'MESH':
                    continue

                try:
                    svg_content = self.process_single_object(obj, target_scale, margin)
                    if svg_content:
                        output_filename = f"{obj.name}_轮廓.svg"
                        output_path = os.path.join(base_dir, output_filename)

                        with open(output_path, "w", encoding="utf-8") as f:
                            f.write(svg_content)

                        print(f"已导出: {obj.name} -> {output_path}")
                        success_count += 1

                except Exception as e:
                    print(f"导出失败 {obj.name}: {e}")

            self.report({'INFO'}, f"导出完成: {success_count}个文件")
        else:
            # 合并导出所有物体
            output_filename = "组合轮廓.svg"
            if len(so) == 1:
                output_filename = f"{so[0].name}.svg"

            output_path = os.path.join(base_dir, output_filename)

            svg_content = self.process_multiple_objects(so, target_scale, margin)
            if svg_content:
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(svg_content)

                self.report({'INFO'}, f"SVG轮廓已保存到: {output_path}")
                print(f"SVG文件已保存到: {output_path}")
            else:
                self.report({'WARNING'}, "没有找到有效的网格数据")
                return {'CANCELLED'}

        return {'FINISHED'}

    def process_single_object(self, obj, target_scale, margin):
        """处理单个物体"""
        all_svg_points = []

        mesh = obj.data
        vertices = mesh.vertices
        vertex_coords = []

        for vert in vertices:
            world_co = obj.matrix_world @ vert.co
            vertex_coords.append((world_co.x, world_co.y, world_co.z))

        if mesh.polygons:
            for poly in mesh.polygons:
                indices = list(poly.vertices)
                for vert_idx in indices:
                    if vert_idx < len(vertex_coords):
                        x, y, _ = vertex_coords[vert_idx]
                        svg_x = x * target_scale
                        svg_y = -y * target_scale
                        all_svg_points.append((svg_x, svg_y))

        if not all_svg_points:
            return None

        xs = [p[0] for p in all_svg_points]
        ys = [p[1] for p in all_svg_points]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        width = max_x - min_x
        height = max_y - min_y

        viewbox_width = width + margin * 2
        viewbox_height = height + margin * 2

        offset_x = -min_x + margin
        offset_y = -min_y + margin

        return self.generate_svg_content(obj, target_scale, offset_x, offset_y,
                                         viewbox_width, viewbox_height)

    def process_multiple_objects(self, objects, target_scale, margin):
        """处理多个物体"""
        all_svg_points = []
        object_data = []

        for obj in objects:
            if obj.type != 'MESH':
                continue

            mesh = obj.data
            vertices = mesh.vertices
            vertex_coords = []

            for vert in vertices:
                world_co = obj.matrix_world @ vert.co
                vertex_coords.append((world_co.x, world_co.y, world_co.z))

            if mesh.polygons:
                obj_points = []
                for poly in mesh.polygons:
                    indices = list(poly.vertices)
                    for vert_idx in indices:
                        if vert_idx < len(vertex_coords):
                            x, y, _ = vertex_coords[vert_idx]
                            svg_x = x * target_scale
                            svg_y = -y * target_scale
                            point = (svg_x, svg_y)
                            obj_points.append(point)
                            all_svg_points.append(point)

                object_data.append({
                    'obj': obj,
                    'points': obj_points,
                    'vertex_coords': vertex_coords
                })

        if not all_svg_points:
            return None

        xs = [p[0] for p in all_svg_points]
        ys = [p[1] for p in all_svg_points]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        width = max_x - min_x
        height = max_y - min_y

        viewbox_width = width + margin * 2
        viewbox_height = height + margin * 2

        offset_x = -min_x + margin
        offset_y = -min_y + margin

        print(f"物理边距: {self.physical_margin_mm}mm")
        print(f"SVG边距: {margin:.6f}")
        print(f"原始图形: 宽{width:.2f} 高{height:.2f}")
        print(f"加{self.physical_margin_mm * 2}mm边距后: 宽{viewbox_width:.2f} 高{viewbox_height:.2f}")

        return self.generate_svg_content_multi(object_data, target_scale, offset_x, offset_y,
                                               viewbox_width, viewbox_height)

    def generate_svg_content(self, obj, target_scale, offset_x, offset_y, viewbox_width, viewbox_height):
        """生成单个物体的SVG内容"""
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {viewbox_width:.6f} {viewbox_height:.6f}">
  <style>
    path {{
      fill: none;
      stroke: #000000;
      stroke-width: {self.stroke_width};
      stroke-linejoin: round;
      stroke-linecap: round;
    }}
  </style>
'''

        mesh = obj.data
        vertices = mesh.vertices
        vertex_coords = []

        for vert in vertices:
            world_co = obj.matrix_world @ vert.co
            vertex_coords.append((world_co.x, world_co.y, world_co.z))

        if mesh.polygons:
            for poly in mesh.polygons:
                indices = list(poly.vertices)
                path_commands = []

                for i, vert_idx in enumerate(indices):
                    if vert_idx < len(vertex_coords):
                        x, y, _ = vertex_coords[vert_idx]
                        svg_x = x * target_scale + offset_x
                        svg_y = -y * target_scale + offset_y

                        if i == 0:
                            path_commands.append(f"M {svg_x:.6f} {svg_y:.6f}")
                        else:
                            path_commands.append(f"L {svg_x:.6f} {svg_y:.6f}")

                if path_commands:
                    path_commands.append("Z")
                    svg_path = " ".join(path_commands)
                    svg_content += f'  <path d="{svg_path}"/>\n'

        svg_content += "</svg>"
        return svg_content

    def generate_svg_content_multi(self, object_data, target_scale, offset_x, offset_y,
                                   viewbox_width, viewbox_height):
        """生成多个物体的SVG内容"""
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {viewbox_width:.6f} {viewbox_height:.6f}">
  <style>
    path {{
      fill: none;
      stroke: #000000;
      stroke-width: {self.stroke_width};
      stroke-linejoin: round;
      stroke-linecap: round;
    }}
  </style>
'''

        for data in object_data:
            obj = data['obj']
            vertex_coords = data['vertex_coords']

            mesh = obj.data
            if mesh.polygons:
                for poly in mesh.polygons:
                    indices = list(poly.vertices)
                    path_commands = []

                    for i, vert_idx in enumerate(indices):
                        if vert_idx < len(vertex_coords):
                            x, y, _ = vertex_coords[vert_idx]
                            svg_x = x * target_scale + offset_x
                            svg_y = -y * target_scale + offset_y

                            if i == 0:
                                path_commands.append(f"M {svg_x:.6f} {svg_y:.6f}")
                            else:
                                path_commands.append(f"L {svg_x:.6f} {svg_y:.6f}")

                    if path_commands:
                        path_commands.append("Z")
                        svg_path = " ".join(path_commands)
                        svg_content += f'  <path d="{svg_path}"/>\n'

        svg_content += "</svg>"
        return svg_content

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout

        # 基础路径
        layout.prop(self, "base_path")

        # 参数设置
        col = layout.column(align=True)
        col.prop(self, "target_scale")
        col.prop(self, "physical_margin_mm")
        col.prop(self, "stroke_width")

        # 导出选项
        layout.separator()
        layout.prop(self, "export_separately")

        if self.export_separately:
            layout.label(text="将为每个物体单独导出SVG", icon='INFO')
        else:
            layout.label(text="将所有物体合并导出为一个SVG", icon='INFO')


class QuickPanel(bpy.types.Panel):
    bl_label = "批量处理"
    bl_idname = "VIEW3D_PT_quick_batch"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "兴起飞高"

    def draw(self, context):
        layout = self.layout

        # 处理按钮
        box = layout.box()
        box.scale_y = 1.5
        box.operator("object.safe_batch_process", icon='PLAY', text="清除内容")

        # 导出按钮组
        box2 = layout.box()

        # 导出SVG按钮（尺寸）
        row = box2.row(align=True)
        row.scale_y = 1.5
        op = row.operator("object.export_svg", icon='EXPORT', text="导出SVG尺寸")

        # 导出SVG轮廓按钮
        row = box2.row(align=True)
        row.scale_y = 1.5
        op = row.operator("object.export_svg_outline", icon='SHADING_WIRE', text="导出SVG轮廓")

        # 显示当前选中物体信息
        obj = bpy.context.active_object
        if obj:
            box2.label(text=f"选中: {obj.name}", icon='OBJECT_DATA')

            # 显示尺寸预览
            if obj.type == 'MESH':
                dim = obj.dimensions
                box2.label(text=f"尺寸: {dim.x:.2f} × {dim.y:.2f} × {dim.z:.2f}")
        else:
            box2.label(text="请选择物体", icon='ERROR')

        # 状态
        mesh_count = len([obj for obj in bpy.context.selected_objects if obj.type == 'MESH'])
        if mesh_count:
            layout.label(text=f"准备处理 {mesh_count} 个网格", icon='MESH_DATA')
        else:
            layout.label(text="请选择网格物体", icon='ERROR')


def register():
    bpy.utils.register_class(SafeBatchProcessor)
    bpy.utils.register_class(ExportSVGOperator)
    bpy.utils.register_class(ExportSVGOutlineOperator)
    bpy.utils.register_class(QuickPanel)


def unregister():
    bpy.utils.unregister_class(SafeBatchProcessor)
    bpy.utils.unregister_class(ExportSVGOperator)
    bpy.utils.unregister_class(ExportSVGOutlineOperator)
    bpy.utils.unregister_class(QuickPanel)


if __name__ == "__main__":
    register()