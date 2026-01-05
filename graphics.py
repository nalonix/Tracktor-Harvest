import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

from constants import (SCREEN_WIDTH, SCREEN_HEIGHT, GAME_DURATION, 
                       GROUND_BROWN, WHITE, BLACK, STATE_MENU, STATE_PLAYING, STATE_GAME_OVER, FIELD_SIZE, TRACTOR_CAPACITY)
from utils import (load_texture, draw_text, setup_lighting, 
                   draw_skybox)
from models import Tractor, WheatField, Store

def main():
    pygame.init()
    pygame.font.init()

    font_large = pygame.font.SysFont('Ink Free', 64, bold=True)
    font_small = pygame.font.SysFont('Ink Free', 32, bold=True)

    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)

    display = (SCREEN_WIDTH, SCREEN_HEIGHT)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Tractor Harvest Mastery")

    glEnable(GL_DEPTH_TEST)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45, display[0] / display[1], 0.1, 300.0)

    glMatrixMode(GL_MODELVIEW)
    
    setup_lighting()
    sky_tex = load_texture('assets/sky.jpg')
    wheat_tex = load_texture('assets/wheatstrand.png')
    dirt_tex = load_texture('assets/dirt.png', wrap_mode=GL_REPEAT, generate_mipmaps=True)
    art_tex = load_texture('assets/art.jpg')
    stack_tex = load_texture('assets/wheatstack.jpg')
    
    tractor = Tractor()
    field = WheatField(texture_id=wheat_tex)
    stores = [Store(-30, -30), Store(30, 30)]

    clock = pygame.time.Clock()
    state = STATE_MENU
    start_time = 0
    timer_remaining = GAME_DURATION
    
    high_score = 0

    while True:
        dt = clock.tick(60) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if state == STATE_MENU:
                    if event.key == pygame.K_SPACE:
                        state = STATE_PLAYING
                        start_time = pygame.time.get_ticks()
                        tractor = Tractor()
                        field = WheatField(texture_id=wheat_tex)
                        timer_remaining = GAME_DURATION
                        stores = [Store(-30, -30), Store(30, 30)]
                elif state == STATE_GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        state = STATE_MENU

        if state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]: tractor.angle += 3
            if keys[pygame.K_RIGHT]: tractor.angle -= 3
            if keys[pygame.K_UP]: tractor.speed = 0.5
            elif keys[pygame.K_DOWN]: tractor.speed = -0.3
            else: tractor.speed *= 0.98
            
            if abs(tractor.speed) <= 0.05:
                tractor.speed = 0
            
            tractor.update()
            field.check_collision(tractor)
            
            # Check for deposit at stores
            for s in stores:
                if s.is_close(tractor.x, tractor.z) and tractor.collected > 0:
                    s.deposit_harvest(tractor.collected)
                    tractor.total_score += tractor.collected
                    tractor.collected = 0
            
            timer_remaining = GAME_DURATION - (pygame.time.get_ticks() - start_time) / 1000.0
            if timer_remaining <= 0:
                timer_remaining = 0
                high_score = max(high_score, tractor.total_score)
                state = STATE_GAME_OVER

        # Camera Setup
        cam_dist = 15
        rad = math.radians(tractor.angle)
        cam_x = tractor.x - math.sin(rad) * cam_dist
        cam_z = tractor.z - math.cos(rad) * cam_dist
        cam_y = 8
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        if state == STATE_MENU:
            # Draw Title Art
            glDisable(GL_LIGHTING)
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, art_tex)
            glColor3f(1, 1, 1)
            
            # Switch to 2D projections for background
            glMatrixMode(GL_PROJECTION)
            glPushMatrix()
            glLoadIdentity()
            glOrtho(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, -1, 1)
            glMatrixMode(GL_MODELVIEW)
            glPushMatrix()
            glLoadIdentity()
            
            glBegin(GL_QUADS)
            glTexCoord2f(0, 0); glVertex2f(0, 0)
            glTexCoord2f(1, 0); glVertex2f(SCREEN_WIDTH, 0)
            glTexCoord2f(1, 1); glVertex2f(SCREEN_WIDTH, SCREEN_HEIGHT)
            glTexCoord2f(0, 1); glVertex2f(0, SCREEN_HEIGHT)
            glEnd()
            
            glMatrixMode(GL_PROJECTION)
            glPopMatrix()
            glMatrixMode(GL_MODELVIEW)
            glPopMatrix()
            glDisable(GL_TEXTURE_2D)
            glEnable(GL_LIGHTING)

            # draw_text("TRACTOR HARVESTER", (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 + 100), font_large, BLACK)
            # draw_text("Press SPACE to Start", (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2), font_small, BLACK)
        
        elif state == STATE_PLAYING:
            gluLookAt(cam_x, cam_y, cam_z, tractor.x, 1.0, tractor.z, 0, 1, 0)

            # Draw Skybox
            glDepthMask(GL_FALSE)
            draw_skybox(sky_tex)
            glDepthMask(GL_TRUE)

            # Draw Ground with Texture
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, dirt_tex)
            glColor3f(1, 1, 1) # Full bright for texture
            glBegin(GL_QUADS)
            glNormal3f(0.0, 1.0, 0.0)
            rep = 20 # Texture repetition
            glTexCoord2f(0, 0); glVertex3f(-FIELD_SIZE*2, 0, -FIELD_SIZE*2)
            glTexCoord2f(rep, 0); glVertex3f(-FIELD_SIZE*2, 0,  FIELD_SIZE*2)
            glTexCoord2f(rep, rep); glVertex3f( FIELD_SIZE*2, 0,  FIELD_SIZE*2)
            glTexCoord2f(0, rep); glVertex3f( FIELD_SIZE*2, 0, -FIELD_SIZE*2)
            glEnd()
            glDisable(GL_TEXTURE_2D)

            for s in stores: s.draw(texture_id=stack_tex)
            tractor.draw()
            field.draw(tractor.angle)
            
            # HUD
            harvest_color = (1.0, 0.2, 0.2) if tractor.collected >= TRACTOR_CAPACITY else WHITE
            draw_text(f"Collected: {tractor.collected}/{TRACTOR_CAPACITY}", (20, SCREEN_HEIGHT - 40), font_small, harvest_color)
            draw_text(f"Total Score: {tractor.total_score}", (20, SCREEN_HEIGHT - 80), font_small)
            timer_color = WHITE if timer_remaining > 10 else (1.0, 0.2, 0.2)
            draw_text(f"Time: {int(timer_remaining)}s", (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 40), font_small, timer_color)

        if state == STATE_MENU:
            # Simple static camera for menu
            gluLookAt(20, 15, 20, 0, 0, 0, 0, 1, 0)
            glDepthMask(GL_FALSE)
            draw_skybox(sky_tex)
            glDepthMask(GL_TRUE)
            draw_text("TRACTOR HARVEST MASTERY", (SCREEN_WIDTH//2 - 400, SCREEN_HEIGHT//2 + 50), font_large, BLACK)
            draw_text("Press SPACE to Start Harvesting!", (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 50), font_small, BLACK)
            draw_text("Use ARROW KEYS to drive", (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 100), font_small, BLACK)
            draw_text("High Score: " + str(high_score), (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 - 150), font_small, BLACK)
 
        if state == STATE_GAME_OVER:
            draw_text("GAME OVER", (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 50), font_large, BLACK)
            draw_text(f"Final Score: {tractor.total_score}", (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 - 20), font_small)
            draw_text("Press SPACE for Main Menu", (SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT//2 - 70), font_small)

        pygame.display.flip()

if __name__ == "__main__":
    main()