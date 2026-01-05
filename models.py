import math
import random
from OpenGL.GL import *
from constants import (WHEAT_COUNT, FIELD_SIZE, STORE_COLOR, ROOF_COLOR, 
                       WHITE, TRACTOR_RED, TRACTOR_GLASS, METAL_GREY, WHEAT_YELLOW, TRACTOR_CAPACITY, BRIGHT_GREEN)
from utils import draw_cube, draw_textured_cube

class Store:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.size = 6.0
        self.stacks = [] # List of (rel_x, rel_z, rotation)

    def deposit_harvest(self, count):
        for _ in range(count):
            # Random position within the square zone
            rx = random.uniform(-self.size/2 + 0.5, self.size/2 - 0.5)
            rz = random.uniform(-self.size/2 + 0.5, self.size/2 - 0.5)
            rot = random.uniform(0, 360)
            self.stacks.append((rx, rz, rot))

    def draw(self, texture_id=None):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        
        # Draw bright green outline square zone
        glDisable(GL_LIGHTING)
        glColor3f(*BRIGHT_GREEN)
        glLineWidth(3.0)
        glBegin(GL_LINE_LOOP)
        glVertex3f(-self.size/2, 0.05, -self.size/2)
        glVertex3f( self.size/2, 0.05, -self.size/2)
        glVertex3f( self.size/2, 0.05,  self.size/2)
        glVertex3f(-self.size/2, 0.05,  self.size/2)
        glEnd()
        glLineWidth(1.0)
        glEnable(GL_LIGHTING)

        # Draw wheat stacks
        for stack in self.stacks:
            glPushMatrix()
            glTranslatef(stack[0], 0.25, stack[1])
            glRotatef(stack[2], 0, 1, 0)
            draw_textured_cube(texture_id, size=0.5)
            glPopMatrix()

        glPopMatrix()

    def is_close(self, x, z):
        dist = math.sqrt((self.x - x)**2 + (self.z - z)**2)
        return dist < (self.size + 2)

class Tractor:
    def __init__(self):
        self.x = 0.0
        self.z = 0.0
        self.angle = 0.0
        self.speed = 0.0
        self.collected = 0
        self.total_score = 0
        self.width = 1.5
        self.header_offset = 2.0 
        self.header_width = 3.0

    def update(self):
        rad = math.radians(self.angle)
        self.x += math.sin(rad) * self.speed
        self.z += math.cos(rad) * self.speed
        # self.speed *= 0.95

    def get_header_pos(self):
        rad = math.radians(self.angle)
        hx = self.x + math.sin(rad) * self.header_offset
        hz = self.z + math.cos(rad) * self.header_offset
        return hx, hz

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0.5, self.z)
        glRotatef(self.angle, 0, 1, 0)

        # Main Body
        glPushMatrix()
        glScalef(1.5, 1.2, 2.5)
        draw_cube(TRACTOR_RED)
        glPopMatrix()

        # Cab
        glPushMatrix()
        glTranslatef(0, 1.2, -0.4)
        glScalef(1.2, 1.2, 1.4)
        draw_cube(TRACTOR_GLASS, transparent=True)
        glPopMatrix()
        
        # Windows Frames
        glPushMatrix()
        glTranslatef(0.6, 1.2, -0.4)
        glScalef(0.1, 1.2, 1.41)
        draw_cube(METAL_GREY)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-0.6, 1.2, -0.4)
        glScalef(0.1, 1.2, 1.41)
        draw_cube(METAL_GREY)
        glPopMatrix()

        # Exhaust Pipe
        glPushMatrix()
        glTranslatef(0.4, 0.8, 0.8)
        glScalef(0.2, 2.0, 0.2)
        draw_cube(METAL_GREY)
        glPopMatrix()
        
        # Bigger Back Wheels
        for wx in [-1.0, 1.0]:
            glPushMatrix()
            glTranslatef(wx, 0.2, -0.8)
            glScalef(0.6, 1.4, 1.4)
            draw_cube(METAL_GREY)
            glPopMatrix()
            
        # Smaller Front Wheels
        for wx in [-0.9, 0.9]:
            glPushMatrix()
            glTranslatef(wx, -0.1, 0.8)
            glScalef(0.4, 0.8, 0.8)
            draw_cube(METAL_GREY)
            glPopMatrix()

        # Header (Harvester part)
        glPushMatrix()
        glTranslatef(0, -0.2, 1.8)
        glScalef(3.5, 0.6, 0.8)
        draw_cube(METAL_GREY)
        glPopMatrix()

        glPopMatrix()

class WheatField:
    def __init__(self, texture_id=None):
        self.wheat_stalks = []
        self.texture_id = texture_id
        for _ in range(WHEAT_COUNT):
            x = random.uniform(-FIELD_SIZE, FIELD_SIZE)
            z = random.uniform(-FIELD_SIZE, FIELD_SIZE)
            if abs(x) < 5 and abs(z) < 5:
                x += 10 if x > 0 else -10
            self.wheat_stalks.append({'x': x, 'z': z, 'active': True})

    def check_collision(self, tractor):
        if tractor.collected >= TRACTOR_CAPACITY:
            return # Storage full
            
        header_x, header_z = tractor.get_header_pos()
        harvest_radius = 2.0 
        for stalk in self.wheat_stalks:
            if stalk['active']:
                dist = math.sqrt((stalk['x'] - header_x)**2 + (stalk['z'] - header_z)**2)
                if dist < harvest_radius:
                    stalk['active'] = False
                    tractor.collected += 1
                    if tractor.collected >= TRACTOR_CAPACITY:
                        break # Stop harvesting once full

    def draw(self, camera_angle):
        if self.texture_id is None:
            # Fallback to lines if no texture
            glDisable(GL_LIGHTING)
            glColor3f(*WHEAT_YELLOW)
            glBegin(GL_LINES)
            for stalk in self.wheat_stalks:
                if stalk['active']:
                    glVertex3f(stalk['x'], 0, stalk['z'])
                    glVertex3f(stalk['x'], 1.5, stalk['z'])
            glEnd()
            glEnable(GL_LIGHTING)
            return

        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)
        
        glEnable(GL_ALPHA_TEST)
        glAlphaFunc(GL_GREATER, 0.4)
        
        glColor3f(1, 1, 1) # Ensure texture shows original colors

        for stalk in self.wheat_stalks:
            if stalk['active']:
                glPushMatrix()
                glTranslatef(stalk['x'], 0.75, stalk['z'])
                # Rotate to face camera (billboarding)
                glRotatef(camera_angle, 0, 1, 0)
                
                # Draw two perpendicular crossing quads
                # Quad 1
                glBegin(GL_QUADS)
                glTexCoord2f(0, 0); glVertex3f(-0.5, -0.75, 0)
                glTexCoord2f(1, 0); glVertex3f( 0.5, -0.75, 0)
                glTexCoord2f(1, 1); glVertex3f( 0.5,  0.75, 0)
                glTexCoord2f(0, 1); glVertex3f(-0.5,  0.75, 0)
                glEnd()
                
                # Quad 2 (Perpendicular)
                glPushMatrix()
                glRotatef(90, 0, 1, 0)
                glBegin(GL_QUADS)
                glTexCoord2f(0, 0); glVertex3f(-0.5, -0.75, 0)
                glTexCoord2f(1, 0); glVertex3f( 0.5, -0.75, 0)
                glTexCoord2f(1, 1); glVertex3f( 0.5,  0.75, 0)
                glTexCoord2f(0, 1); glVertex3f(-0.5,  0.75, 0)
                glEnd()
                glPopMatrix()
                
                glPopMatrix()

        glDisable(GL_ALPHA_TEST)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
