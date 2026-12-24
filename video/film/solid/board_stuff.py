"""What the things on the table are made of: ebony, ivory, blue faience, black stone."""

import bpy

Colour = tuple[float, float, float]
BRONZE = (0.0, (0.02, 0.021, 0.023)), (0.12, (0.19, 0.20, 0.215))  # how pale the scan is there, and the metal's colour
GLOW = 0.07  # light that has come through the alabaster
SHINE, METAL = (0.32, 0.58), 0.9  # the smoothest and the roughest places


class Stuff:
    """A material under construction: the main shader, and noise to break up its evenness."""

    def __init__(self, name: str, **inputs: object) -> None:
        self.made = bpy.data.materials.new(name)
        self.made.use_nodes = True
        self.nodes, self.links = self.made.node_tree.nodes, self.made.node_tree.links
        self.main = self.nodes["Principled BSDF"]
        for key, value in inputs.items():
            self.main.inputs[key.replace("_", " ")].default_value = value
        self.where = self.nodes.new("ShaderNodeTexCoord")
        self.bumps = None

    def noise(self, scale: float, stretch: Colour = (1, 1, 1), detail: float = 6) -> bpy.types.NodeSocket:
        """A cloud pattern fixed to the object, moved by its own random number so that no two look the same."""
        mapping, cloud = self.nodes.new("ShaderNodeMapping"), self.nodes.new("ShaderNodeTexNoise")
        info, spread = self.nodes.new("ShaderNodeObjectInfo"), self.nodes.new("ShaderNodeMath")
        spread.operation, spread.inputs[1].default_value = "MULTIPLY", 50
        mapping.inputs["Scale"].default_value = stretch
        cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = scale, detail
        self.links.new(info.outputs["Random"], spread.inputs[0])
        self.links.new(spread.outputs[0], mapping.inputs["Location"])
        self.links.new(self.where.outputs["Object"], mapping.inputs["Vector"])
        self.links.new(mapping.outputs[0], cloud.inputs["Vector"])
        return cloud.outputs["Fac"]

    def ramp(self, value: bpy.types.NodeSocket, low: tuple[float, Colour], high: tuple[float, Colour],
             into: str) -> None:
        """Turns the pattern into colours between two (place, colour) stops and feeds an input of the main shader."""
        ramp = self.nodes.new("ShaderNodeValToRGB")
        for stop, (at, colour) in zip(ramp.color_ramp.elements, (low, high), strict=True):
            stop.position, stop.color = at, (*colour, 1)
        self.links.new(value, ramp.inputs[0])
        self.links.new(ramp.outputs[0], self.main.inputs[into])

    def bump(self, value: bpy.types.NodeSocket, strength: float, distance: float) -> None:
        """Adds a small unevenness of the surface to those already there."""
        bump = self.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = strength, distance
        self.links.new(value, bump.inputs["Height"])
        if self.bumps:
            self.links.new(self.bumps, bump.inputs["Normal"])
        self.bumps = bump.outputs[0]
        self.links.new(self.bumps, self.main.inputs["Normal"])


def grey(level: float) -> Colour:
    return level, level, level


def ebony() -> bpy.types.Material:
    """Black wood with a fine grain along the box, rubbed to a dull shine."""
    stuff = Stuff("Ebony", Specular_IOR_Level=0.45)
    grain = stuff.noise(9, (0.35, 5, 5), 9)
    stuff.ramp(grain, (0.3, grey(0.006)), (0.75, grey(0.022)), "Base Color")
    stuff.ramp(stuff.noise(5), (0.3, grey(0.24)), (0.75, grey(0.46)), "Roughness")
    stuff.bump(grain, 0.35, 0.012)
    return stuff.made


def ivory() -> bpy.types.Material:
    """Old ivory: pale, a little uneven, with fine lines."""
    stuff = Stuff("Ivory", Specular_IOR_Level=0.5)
    stuff.ramp(stuff.noise(2.6, (1, 3, 1), 8), (0.28, (0.58, 0.58, 0.57)), (0.68, (0.86, 0.86, 0.84)), "Base Color")
    stuff.ramp(stuff.noise(7), (0.3, grey(0.24)), (0.75, grey(0.5)), "Roughness")
    stuff.bump(stuff.noise(12, (0.6, 7, 0.6), 8), 0.12, 0.012)
    stuff.bump(stuff.noise(40), 0.12, 0.008)
    return stuff.made


def alabaster() -> bpy.types.Material:
    """White alabaster, handled for ages: clouded, veined and pitted, rubbed bright in places, light a little way in."""
    stuff = Stuff("Alabaster", Specular_IOR_Level=0.5, Subsurface_Weight=0.45, Subsurface_Scale=0.09,
                  Subsurface_Radius=(1.0, 0.95, 0.9), Emission_Color=(0.95, 0.97, 1, 1), Emission_Strength=GLOW)
    stuff.ramp(stuff.noise(4, (1, 1, 2.4), 12), (0.40, (0.50, 0.51, 0.53)), (0.54, (0.97, 0.97, 0.965)), "Base Color")
    stuff.ramp(stuff.noise(6, detail=9), (0.35, grey(0.20)), (0.68, grey(0.62)), "Roughness")
    stuff.bump(stuff.noise(4, detail=3), 0.25, 0.02)
    stuff.bump(stuff.noise(38, (1, 1, 0.5), 8), 0.22, 0.008)
    return stuff.made


def faience() -> bpy.types.Material:
    """Egyptian faience: blue glaze that pools darker and is worn pale in places."""
    stuff = Stuff("Faience", Coat_Weight=0.7, Coat_Roughness=0.12, Specular_IOR_Level=0.5)
    stuff.ramp(stuff.noise(5.5, detail=9), (0.33, (0.004, 0.085, 0.24)), (0.70, (0.03, 0.40, 0.56)), "Base Color")
    stuff.ramp(stuff.noise(9), (0.3, grey(0.22)), (0.75, grey(0.5)), "Roughness")
    stuff.bump(stuff.noise(16), 0.3, 0.02)
    return stuff.made


def stone() -> bpy.types.Material:
    """The black stone table, worn smooth, so that the Moon lies in it as a soft streak."""
    stuff = Stuff("Stone", Specular_IOR_Level=0.5)
    stuff.ramp(stuff.noise(30, detail=8), (0.3, grey(0.008)), (0.8, grey(0.016)), "Base Color")
    stuff.ramp(stuff.noise(2.5, detail=12), (0.3, grey(0.20)), (0.75, grey(0.27)), "Roughness")
    return stuff.made


def basalt() -> bpy.types.Material:
    """Black stone cut by hand: almost even, with a fine grain that catches light at the edges."""
    stuff = Stuff("Basalt", Specular_IOR_Level=0.5)
    stuff.ramp(stuff.noise(260, detail=9), (0.3, grey(0.022)), (0.75, grey(0.046)), "Base Color")
    stuff.ramp(stuff.noise(40, detail=9), (0.35, grey(0.44)), (0.7, grey(0.64)), "Roughness")
    stuff.bump(stuff.noise(200, detail=4), 0.35, 0.0015)
    stuff.bump(stuff.noise(18), 0.4, 0.006)
    return stuff.made


def bronze(scan: bpy.types.Material) -> None:
    """Turns a scan's own material into dark metal: its colours in grey, its fine relief kept, its shine uneven."""
    nodes, links = scan.node_tree.nodes, scan.node_tree.links
    main = nodes["Principled BSDF"]
    into = main.inputs["Base Color"]
    pale, ramp = nodes.new("ShaderNodeRGBToBW"), nodes.new("ShaderNodeValToRGB")
    links.new(into.links[0].from_socket, pale.inputs[0])
    links.new(pale.outputs[0], ramp.inputs[0])
    for stop, (at, colour) in zip(ramp.color_ramp.elements, BRONZE, strict=True):
        stop.position, stop.color = at, (*colour, 1)
    links.new(ramp.outputs[0], into)
    cloud, worn = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMapRange")
    cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = 22, 9
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], cloud.inputs["Vector"])
    links.new(cloud.outputs["Fac"], worn.inputs["Value"])
    for name, value in zip(("From Min", "From Max", "To Min", "To Max"), (0.3, 0.7, *SHINE), strict=True):
        worn.inputs[name].default_value = value
    links.new(worn.outputs[0], main.inputs["Roughness"])
    main.inputs["Metallic"].default_value = METAL
