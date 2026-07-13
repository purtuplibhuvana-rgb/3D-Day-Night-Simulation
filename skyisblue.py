import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math

# Initialize display dimensions
DISPLAY_WIDTH = 800
DISPLAY_HEIGHT = 600

class Sun:
    def __init__(self):
        self.radius = 0.25
        self.y = -1.0  # Start below horizon
        self.x = 0
        self.speed = 0.005
        self.orbit_angle = 0
        self.ascending = True
        self.paused = False
        
    def update(self):
        if not self.paused:
            self.orbit_angle += 0.001 if self.ascending else -0.001
            
            if self.ascending:
                self.y += self.speed
                if self.y > 2.0:
                    self.ascending = False
            else:
                self.y -= self.speed
                if self.y < -1.0:
                    self.ascending = True
                    
            self.x = math.sin(self.orbit_angle) * 1.0

    def toggle_pause(self):
        self.paused = not self.paused

    def get_position_factor(self):
        return max(0, min(1, (self.y + 1.0) / 3.0))

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0.0)
        
        pos_factor = self.get_position_factor()
        if pos_factor > 0.75:
            glColor3f(1.0, 1.0, 0.8)
        elif pos_factor > 0.5:
            glColor3f(1.0, 0.9, 0.6)
        elif pos_factor > 0.25:
            glColor3f(1.0, 0.6, 0.2)
        else:
            glColor3f(0.9, 0.3, 0.1)
            
        quad = gluNewQuadric()
        gluSphere(quad, self.radius, 32, 32)
        
        if pos_factor > 0.25:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(1.0, 0.9, 0.5, 0.2)
            gluSphere(quad, self.radius*1.5, 32, 32)
            glDisable(GL_BLEND)
            
        glPopMatrix()

def set_sky_color(sun):
    pos_factor = sun.get_position_factor()
    
    if pos_factor > 0.75:
        r, g, b = 0.2, 0.6, 1.0
    elif pos_factor > 0.5:
        t = (pos_factor - 0.5) / 0.25
        r = 0.1 * (1-t) + 0.2*t
        g = 0.3 * (1-t) + 0.6*t
        b = 0.7 * (1-t) + 1.0*t
    elif pos_factor > 0.25:
        t = (pos_factor - 0.25) / 0.25
        r = 0.2 * (1-t) + 0.1*t
        g = 0.2 * (1-t) + 0.3*t
        b = 0.4 * (1-t) + 0.7*t
    elif pos_factor > 0.1:
        t = (pos_factor - 0.1) / 0.15
        r = 0.5 * (1-t) + 0.2*t
        g = 0.2 * (1-t) + 0.2*t
        b = 0.1 * (1-t) + 0.4*t
    else:
        t = pos_factor / 0.1
        r = 0.1 * (1-t) + 0.02*t
        g = 0.1 * (1-t) + 0.02*t
        b = 0.2 * (1-t) + 0.05*t
    
    glClearColor(r, g, b, 1.0)

def draw_tree(x_pos, z_pos, height=1.0):
    # Trunk
    trunk_height = height * 0.4
    trunk_width = height * 0.05
    glPushMatrix()
    glTranslatef(x_pos, -1.0, z_pos)
    glColor3f(0.4, 0.2, 0.1)  # Brown
    glBegin(GL_QUADS)
    glVertex3f(-trunk_width, 0, -trunk_width)
    glVertex3f(trunk_width, 0, -trunk_width)
    glVertex3f(trunk_width, trunk_height, -trunk_width)
    glVertex3f(-trunk_width, trunk_height, -trunk_width)
    glEnd()
    
    # Leaves (cone shape)
    leaves_height = height * 0.6
    leaves_width = height * 0.3
    glTranslatef(0, trunk_height, 0)
    glColor3f(0.1, 0.4, 0.1)  # Green
    quad = gluNewQuadric()
    gluCylinder(quad, leaves_width, 0, leaves_height, 8, 1)
    glPopMatrix()

def draw_ground(sun):
    pos_factor = sun.get_position_factor()
    
    day_color = [0.2, 0.5, 0.1]
    night_color = [0.05, 0.05, 0.1]
    
    ground_color = [
        day_color[i] * pos_factor + night_color[i] * (1 - pos_factor)
        for i in range(3)
    ]
    
    # Draw ground plane
    glBegin(GL_QUADS)
    glColor3fv(ground_color)
    glVertex3f(-5.0, -1.0, -5.0)
    glVertex3f(-5.0, -1.0, 5.0)
    glVertex3f(5.0, -1.0, 5.0)
    glVertex3f(5.0, -1.0, -5.0)
    glEnd()
    
    # Draw horizon line
    glLineWidth(2.0)
    glBegin(GL_LINES)
    glColor3f(0, 0, 0)
    glVertex3f(-5.0, -1.0, 0)
    glVertex3f(5.0, -1.0, 0)
    glEnd()
    
    darker_color = [x * 0.7 for x in ground_color]
    
    # Draw hills/mountains
    glBegin(GL_TRIANGLES)
    glColor3fv(darker_color)
    glVertex3f(-3.0, -1.0, 2.0)
    glVertex3f(-2.5, -0.5, 2.0)
    glVertex3f(-2.0, -1.0, 2.0)
    glVertex3f(1.0, -1.0, 3.0)
    glVertex3f(2.0, -0.7, 3.0)
    glVertex3f(3.0, -1.0, 3.0)
    glEnd()
    
    # Draw two trees
    draw_tree(-1.5, 1.5)  # Left tree
    draw_tree(1.5, 1.0)   # Right tree

def draw_stars(sun):
    pos_factor = sun.get_position_factor()
    if pos_factor < 0.25:
        visibility = 1.0 - (pos_factor / 0.25)
        
        glPointSize(1.5)
        glBegin(GL_POINTS)
        for _ in range(200):
            x = np.random.uniform(-5.0, 5.0)
            y = np.random.uniform(-0.9, 2.0)
            z = np.random.uniform(-5.0, 5.0)
            brightness = np.random.uniform(0.3, 1.0) * visibility
            glColor3f(brightness, brightness, brightness)
            glVertex3f(x, y, z)
        glEnd()

def draw_atmosphere(sun):
    pos_factor = sun.get_position_factor()
    if pos_factor > 0.1:
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        if pos_factor > 0.75:
            color = [0.7, 0.8, 1.0]
            alpha = 0.1
        elif pos_factor > 0.5:
            t = (pos_factor - 0.5) / 0.25
            color = [0.7, 0.5 + 0.3*t, 0.8]
            alpha = 0.1 * t
        else:
            t = (pos_factor - 0.1) / 0.4
            color = [0.8 + 0.2*t, 0.3 + 0.2*t, 0.5]
            alpha = 0.15 * t
        
        glBegin(GL_QUAD_STRIP)
        for i in range(21):
            x = -5.0 + i * 0.5
            glColor4f(color[0], color[1], color[2], alpha)
            glVertex3f(x, -1.0, 0.1)
            glColor4f(color[0], color[1], color[2], 0)
            glVertex3f(x, 3.0, 0.1)
        glEnd()
        glDisable(GL_BLEND)

def initialize():
    pygame.init()
    display = (DISPLAY_WIDTH, DISPLAY_HEIGHT)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    gluPerspective(45, (DISPLAY_WIDTH/DISPLAY_HEIGHT), 0.1, 50.0)
    glTranslatef(0.0, 0.0, -5)
    glEnable(GL_DEPTH_TEST)
    return display

def main():
    display = initialize()
    sun = Sun()
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    sun.toggle_pause()
        
        sun.update()
        set_sky_color(sun)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        draw_ground(sun)
        draw_atmosphere(sun)
        draw_stars(sun)
        sun.draw()
        
        # Display pause status
        font = pygame.font.SysFont('Arial', 20)
        text = font.render("PAUSED" if sun.paused else "", True, (255, 255, 255))
        text_rect = text.get_rect(center=(DISPLAY_WIDTH/2, 30))
        
        # Switch to 2D rendering for text
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, DISPLAY_WIDTH, DISPLAY_HEIGHT, 0)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # Render text
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        text_surface = pygame.image.tostring(text, 'RGBA', True)
        glRasterPos2d(text_rect.x, text_rect.y)
        glDrawPixels(text_rect.width, text_rect.height, GL_RGBA, GL_UNSIGNED_BYTE, text_surface)
        
        # Restore 3D rendering
        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()