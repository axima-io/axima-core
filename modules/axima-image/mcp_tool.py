from mcp import Tool


def _ppm(args):
    from image import Image, write_ppm
    img = Image(2, 2, [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)])
    return {"ppm": write_ppm(img)}


def register(server):
    server.register(Tool("image_ppm", "PPM image demo", {"type": "object", "properties": {}}, _ppm))
