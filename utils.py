import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import os
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE

def load_texture(filename, wrap_mode=GL_CLAMP_TO_EDGE, generate_mipmaps=False):
    if not os.path.exists(filename):
        print(f"Texture not found: {filename}")
        return None
    
    try:
        textureSurface = pygame.image.load(filename)
        
        # Force conversion to a standard format to avoid driver/alignment issues
        if textureSurface.get_flags() & pygame.SRCALPHA:
            textureSurface = textureSurface.convert_alpha()
            format_str = "RGBA"
            gl_format = GL_RGBA
        else:
            textureSurface = textureSurface.convert()
            format_str = "RGB"
            gl_format = GL_RGB
            
        width = textureSurface.get_width()
        height = textureSurface.get_height()
        
        # Convert to raw byte string
        textureData = pygame.image.tostring(textureSurface, format_str, True)
        
        texid = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texid)
        
        # Set alignment to 1 to handle non-power-of-two/odd widths safely
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
        
        glTexImage2D(GL_TEXTURE_2D, 0, gl_format, width, height, 0, gl_format, GL_UNSIGNED_BYTE, textureData)
        
        if generate_mipmaps:
            glGenerateMipmap(GL_TEXTURE_2D)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_NEAREST)
        else:
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
            
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap_mode)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, wrap_mode)
        
        return texid
    except Exception as e:
        print(f"Failed to load texture {filename}: {e}")
        return None

def draw_text(text, position, font, color=WHITE):
    """Renders text using Pygame and displays it in OpenGL."""
    text_surface = font.render(text, True, (int(color[0]*255), int(color[1]*255), int(color[2]*255)))
    text_data = pygame.image.tostring(text_surface, "RGBA", True)
    width, height = text_surface.get_size()

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Save current matrices
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, -1, 1)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, text_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(position[0], position[1])
    glTexCoord2f(1, 0); glVertex2f(position[0] + width, position[1])
    glTexCoord2f(1, 1); glVertex2f(position[0] + width, position[1] + height)
    glTexCoord2f(0, 1); glVertex2f(position[0], position[1] + height)
    glEnd()
    
    glDeleteTextures([tex_id])
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    
    light_pos = [20.0, 50.0, 20.0, 0.0] 
    ambient_light = [0.4, 0.4, 0.4, 1.0]
    diffuse_light = [1.0, 1.0, 0.9, 1.0]
    specular_light = [1.0, 1.0, 1.0, 1.0]

    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    glLightfv(GL_LIGHT0, GL_AMBIENT, ambient_light)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, diffuse_light)
    glLightfv(GL_LIGHT0, GL_SPECULAR, specular_light)

def draw_cube(color, transparent=False):
    if transparent:
        glEnable(GL_BLEND)
        glDepthMask(GL_FALSE)
        if len(color) == 3:
            glColor4f(color[0], color[1], color[2], 0.5)
        else:
            glColor4f(*color)
    else:
        glColor3f(*color)
        
    glBegin(GL_QUADS)
    # Front Face
    glNormal3f(0.0, 0.0, 1.0)
    glVertex3f(-0.5, -0.5,  0.5); glVertex3f( 0.5, -0.5,  0.5)
    glVertex3f( 0.5,  0.5,  0.5); glVertex3f(-0.5,  0.5,  0.5)
    # Back Face
    glNormal3f(0.0, 0.0, -1.0)
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f(-0.5,  0.5, -0.5)
    glVertex3f( 0.5,  0.5, -0.5); glVertex3f( 0.5, -0.5, -0.5)
    # Top Face
    glNormal3f(0.0, 1.0, 0.0)
    glVertex3f(-0.5,  0.5, -0.5); glVertex3f(-0.5,  0.5,  0.5)
    glVertex3f( 0.5,  0.5,  0.5); glVertex3f( 0.5,  0.5, -0.5)
    # Bottom Face
    glNormal3f(0.0, -1.0, 0.0)
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f( 0.5, -0.5, -0.5)
    glVertex3f( 0.5, -0.5,  0.5); glVertex3f(-0.5, -0.5,  0.5)
    # Right face
    glNormal3f(1.0, 0.0, 0.0)
    glVertex3f( 0.5, -0.5, -0.5); glVertex3f( 0.5,  0.5, -0.5)
    glVertex3f( 0.5,  0.5,  0.5); glVertex3f( 0.5, -0.5,  0.5)
    # Left Face
    glNormal3f(-1.0, 0.0, 0.0)
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f(-0.5, -0.5,  0.5)
    glVertex3f(-0.5,  0.5,  0.5); glVertex3f(-0.5,  0.5, -0.5)
    glEnd()

    if transparent:
        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)

def draw_textured_cube(texture_id, size=1.0):
    if texture_id is None:
        draw_cube(WHITE)
        return
        
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glColor3f(1, 1, 1)
    
    half = size / 2.0
    glBegin(GL_QUADS)
    # Front Face
    glNormal3f(0.0, 0.0, 1.0)
    glTexCoord2f(0, 0); glVertex3f(-half, -half,  half)
    glTexCoord2f(1, 0); glVertex3f( half, -half,  half)
    glTexCoord2f(1, 1); glVertex3f( half,  half,  half)
    glTexCoord2f(0, 1); glVertex3f(-half,  half,  half)
    # Back Face
    glNormal3f(0.0, 0.0, -1.0)
    glTexCoord2f(1, 0); glVertex3f(-half, -half, -half)
    glTexCoord2f(1, 1); glVertex3f(-half,  half, -half)
    glTexCoord2f(0, 1); glVertex3f( half,  half, -half)
    glTexCoord2f(0, 0); glVertex3f( half, -half, -half)
    # Top Face
    glNormal3f(0.0, 1.0, 0.0)
    glTexCoord2f(0, 1); glVertex3f(-half,  half, -half)
    glTexCoord2f(0, 0); glVertex3f(-half,  half,  half)
    glTexCoord2f(1, 0); glVertex3f( half,  half,  half)
    glTexCoord2f(1, 1); glVertex3f( half,  half, -half)
    # Bottom Face
    glNormal3f(0.0, -1.0, 0.0)
    glTexCoord2f(1, 1); glVertex3f(-half, -half, -half)
    glTexCoord2f(0, 1); glVertex3f( half, -half, -half)
    glTexCoord2f(0, 0); glVertex3f( half, -half,  half)
    glTexCoord2f(1, 0); glVertex3f(-half, -half,  half)
    # Right face
    glNormal3f(1.0, 0.0, 0.0)
    glTexCoord2f(1, 0); glVertex3f( half, -half, -half)
    glTexCoord2f(1, 1); glVertex3f( half,  half, -half)
    glTexCoord2f(0, 1); glVertex3f( half,  half,  half)
    glTexCoord2f(0, 0); glVertex3f( half, -half,  half)
    # Left Face
    glNormal3f(-1.0, 0.0, 0.0)
    glTexCoord2f(0, 0); glVertex3f(-half, -half, -half)
    glTexCoord2f(1, 0); glVertex3f(-half, -half,  half)
    glTexCoord2f(1, 1); glVertex3f(-half,  half,  half)
    glTexCoord2f(0, 1); glVertex3f(-half,  half, -half)
    glEnd()
    glDisable(GL_TEXTURE_2D)

def draw_skybox(texture_id):
    if texture_id is None: return
    glDisable(GL_LIGHTING) 
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glColor3f(1, 1, 1)
    size = 200
    glPushMatrix()
    glBegin(GL_QUADS)
    # Front
    glTexCoord2f(0, 0); glVertex3f(-size, -size, size)
    glTexCoord2f(1, 0); glVertex3f(size, -size, size)
    glTexCoord2f(1, 1); glVertex3f(size, size, size)
    glTexCoord2f(0, 1); glVertex3f(-size, size, size)
    # Back
    glTexCoord2f(0, 0); glVertex3f(size, -size, -size)
    glTexCoord2f(1, 0); glVertex3f(-size, -size, -size)
    glTexCoord2f(1, 1); glVertex3f(-size, size, -size)
    glTexCoord2f(0, 1); glVertex3f(size, size, -size)
    # Left
    glTexCoord2f(0, 0); glVertex3f(-size, -size, -size)
    glTexCoord2f(1, 0); glVertex3f(-size, -size, size)
    glTexCoord2f(1, 1); glVertex3f(-size, size, size)
    glTexCoord2f(0, 1); glVertex3f(-size, size, -size)
    # Right
    glTexCoord2f(0, 0); glVertex3f(size, -size, size)
    glTexCoord2f(1, 0); glVertex3f(size, -size, -size)
    glTexCoord2f(1, 1); glVertex3f(size, size, -size)
    glTexCoord2f(0, 1); glVertex3f(size, size, size)
    # Top
    glTexCoord2f(0, 0); glVertex3f(-size, size, size)
    glTexCoord2f(1, 0); glVertex3f(size, size, size)
    glTexCoord2f(1, 1); glVertex3f(size, size, -size)
    glTexCoord2f(0, 1); glVertex3f(-size, size, -size)
    glEnd()
    glPopMatrix()
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING) 
