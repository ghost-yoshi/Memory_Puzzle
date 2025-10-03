# First Try With Pygame, Memory Puzzle

import pygame, sys, random
from pygame.locals import *

# 

FPS = 30
WindowWidth = 640 # size of window's width in pixels
WindowHeight = 480 # size of windows' height in pixels
RevealSpeed = 8 # speed boxes' sliding reveals and covers
BoxSize = 40 # size of box height & width in pixels
GapSize = 10 # size of gap between boxes in pixels
BoardWidth = 10 # number of columns of icons
BoardHeight = 7 # number of rows of icons
assert (BoardWidth * BoardHeight) % 2 == 0, 'Board needs to have an even number of boxes for pairs of matches.'
XMARGIN = int((WindowWidth - (BoardWidth * (BoxSize + GapSize))) / 2)
YMARGIN = int((WindowHeight - (BoardHeight * (BoxSize + GapSize))) / 2)

# color 

GRAY = (100, 100, 100)
NAVYBLUE = (60, 60, 100)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 127, 0)
PURPLE = (255, 0, 255)
CYAN = (0, 255, 255)

BGCOLOR = NAVYBLUE
LIGHTBGCOLOR = GRAY
BOXCOLOR = WHITE
HIGHLIGHTCOLOR = BLUE

DONUT = 'donut'
SQUARE = 'square'
LINES = 'lines'
DIAMOND = 'diamond'
OVAL = 'oval'

Colors = (GRAY, NAVYBLUE, WHITE, RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, CYAN)
Shapes = (DONUT, SQUARE, LINES, DIAMOND, OVAL)

assert len(Colors)*len(Shapes)*2 >= BoardWidth * BoardHeight

# main function of the game 

def main():
    global FpsClock, Window
    pygame.init()
    FpsClock = pygame.time.Clock()
    Window = pygame.display.set_mode((WindowWidth, WindowHeight))

    mouseX= 0
    mouseY = 0
    pygame.display.set_caption('Memory Game')
    
    mainBoard = getRandomizedBoard()
    revealedBoxes = generateRevealedBoxesData(False)

    firstSelection = None 

    Window.fill(BGCOLOR)
    startGameAnimation(mainBoard)

    running = True

    while running:
        mouseClicked = False

        Window.fill(BGCOLOR)
        drawBoard(mainBoard, revealedBoxes)


        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYUP and event.key == K_ESCAPE):
                running = False
            elif event.type == MOUSEMOTION:
                mouseX, mouseY = event.pos
            elif event.type == MOUSEBUTTONUP:
                mouseX, mouseY = event.pos
                mouseClicked = True

        boxx, boxy = getBoxAtPixel(mouseX, mouseY)
        if boxx != None and boxy != None: # current on a box
            if not revealedBoxes[boxx][boxy]:
                drawHighlightBox(boxx, boxy)
            if not revealedBoxes[boxx][boxy] and mouseClicked : 
                revealBoxesAnimation(mainBoard, [(boxx, boxy)])
                revealedBoxes[boxx][boxy] = True # set as the box is revealed.
                if firstSelection == None:
                    firstSelection = (boxx, boxy)
                else : # the current box is the second one
                    icone1shape, iconeColor1 = getShapeAndColor(mainBoard, firstSelection[0], firstSelection[1])
                    icone2shape, iconeColor2 = getShapeAndColor(mainBoard, boxx, boxy)
                    if icone1shape != icone2shape or iconeColor1 != iconeColor2:

                        pygame.time.wait(1000) 
                        coverBoxesAnimation(mainBoard, [(firstSelection[0], firstSelection[1]), (boxx, boxy)])
                        revealedBoxes[firstSelection[0]], [firstSelection[1]] = False
                        revealedBoxes[boxx][boxy] = False
                    
                    elif hasWon(revealedBoxes):
                        gameWonAnimation(mainBoard)
                        pygame.time.wait(2000)

                        #reset the board
                        mainBoard = getRandomizedBoard()
                        revealedBoxes = generateRevealedBoxesData(False)

                        #show the fully unrevealed board for a second
                        drawBoard(mainBoard, revealedBoxes)
                        pygame.display.update()
                        pygame.time.wait(1000)

                        #replay the start game animation
                        startGameAnimation(mainBoard)

                    firstSelection = None

        pygame.display.update()
        FpsClock.tick(FPS)

    pygame.quit()
    sys.exit()



def generateRevealedBoxesData(val):
    revealedBoxes = []
    for i in range(BoardWidth):
        revealedBoxes.append([val] * BoardHeight)
    return revealedBoxes


def getRandomizedBoard():
    # Get a list of every possible shape in every possible color.
    icons = []
    for color in Colors:
        for shape in Shapes:
            icons.append( (shape, color) )

    random.shuffle(icons) # randomize the order of the icons list
    numIconsUsed = int(BoardWidth * BoardHeight / 2) # calculate how many icons are needed
    icons = icons[:numIconsUsed] * 2 # make two of each
    random.shuffle(icons)

    # Create the board data structure, with randomly placed icons.
    board = []
    for x in range(BoardWidth):
        column = []
        for y in range(BoardHeight):
            column.append(icons[0])
            del icons[0] # remove the icons as we assign them
        board.append(column)
    return board


def splitIntoGroupsOf(groupSize, theList):
    # splits a list into a list of lists, where the inner lists have at
    # most groupSize number of items.
    result = []
    for i in range(0, len(theList), groupSize):
        result.append(theList[i:i + groupSize])
    return result


def leftTopCoordsOfBox(boxx, boxy):
    # Convert board coordinates to pixel coordinates
    left = boxx * (BoxSize
 + GapSize) + XMARGIN
    top = boxy * (BoxSize
 + GapSize) + YMARGIN
    return (left, top)


def getBoxAtPixel(x, y):
    for boxx in range(BoardWidth):
        for boxy in range(BoardHeight):
            left, top = leftTopCoordsOfBox(boxx, boxy)
            boxRect = pygame.Rect(left, top, BoxSize
        , BoxSize
        )
            if boxRect.collidepoint(x, y):
                return (boxx, boxy)
    return (None, None)


def drawIcon(shape, color, boxx, boxy):
    quarter = int(BoxSize
 * 0.25) # syntactic sugar
    half =    int(BoxSize
 * 0.5)  # syntactic sugar

    left, top = leftTopCoordsOfBox(boxx, boxy) # get pixel coords from board coords
    # Draw the shapes
    if shape == DONUT:
        pygame.draw.circle(Window, color, (left + half, top + half), half - 5)
        pygame.draw.circle(Window, BGCOLOR, (left + half, top + half), quarter - 5)
    elif shape == SQUARE:
        pygame.draw.rect(Window, color, (left + quarter, top + quarter, BoxSize
     - half, BoxSize
     - half))
    elif shape == DIAMOND:
        pygame.draw.polygon(Window, color, ((left + half, top), (left + BoxSize
     - 1, top + half), (left + half, top + BoxSize
     - 1), (left, top + half)))
    elif shape == LINES:
        for i in range(0, BoxSize
    , 4):
            pygame.draw.line(Window, color, (left, top + i), (left + i, top))
            pygame.draw.line(Window, color, (left + i, top + BoxSize
         - 1), (left + BoxSize
         - 1, top + i))
    elif shape == OVAL:
        pygame.draw.ellipse(Window, color, (left, top + quarter, BoxSize
    , half))


def getShapeAndColor(board, boxx, boxy):
    # shape value for x, y spot is stored in board[x][y][0]
    # color value for x, y spot is stored in board[x][y][1]
    return board[boxx][boxy][0], board[boxx][boxy][1]


def drawBoxCovers(board, boxes, coverage):
    # Draws boxes being covered/revealed. "boxes" is a list
    # of two-item lists, which have the x & y spot of the box.
    for box in boxes:
        left, top = leftTopCoordsOfBox(box[0], box[1])
        pygame.draw.rect(Window, BGCOLOR, (left, top, BoxSize
    , BoxSize
    ))
        shape, color = getShapeAndColor(board, box[0], box[1])
        drawIcon(shape, color, box[0], box[1])
        if coverage > 0: # only draw the cover if there is an coverage
            pygame.draw.rect(Window, BOXCOLOR, (left, top, coverage, BoxSize
        ))
    pygame.display.update()
    FpsClock.tick(FPS)


def revealBoxesAnimation(board, boxesToReveal):
    # Do the "box reveal" animation.
    for coverage in range(BoxSize
, (-RevealSpeed) - 1, -RevealSpeed):
        drawBoxCovers(board, boxesToReveal, coverage)


def coverBoxesAnimation(board, boxesToCover):
    # Do the "box cover" animation.
    for coverage in range(0, BoxSize + RevealSpeed, RevealSpeed):
        drawBoxCovers(board, boxesToCover, coverage)


def drawBoard(board, revealed):
    # Draws all of the boxes in their covered or revealed state.
    for boxx in range(BoardWidth):
        for boxy in range(BoardHeight):
            left, top = leftTopCoordsOfBox(boxx, boxy)
            if not revealed[boxx][boxy]:
                # Draw a covered box.
                pygame.draw.rect(Window, BOXCOLOR, (left, top, BoxSize
            , BoxSize
            ))
            else:
                # Draw the (revealed) icon.
                shape, color = getShapeAndColor(board, boxx, boxy)
                drawIcon(shape, color, boxx, boxy)


def drawHighlightBox(boxx, boxy):
    left, top = leftTopCoordsOfBox(boxx, boxy)
    pygame.draw.rect(Window, HIGHLIGHTCOLOR, (left - 5, top - 5, BoxSize
 + 10, BoxSize
 + 10), 4)


def startGameAnimation(board):
    # Randomly reveal the boxes 8 at a time.
    coveredBoxes = generateRevealedBoxesData(False)
    boxes = []
    for x in range(BoardWidth):
        for y in range(BoardHeight):
            boxes.append( (x, y) )
    random.shuffle(boxes)
    boxGroups = splitIntoGroupsOf(8, boxes)

    drawBoard(board, coveredBoxes)
    for boxGroup in boxGroups:
        revealBoxesAnimation(board, boxGroup)
        coverBoxesAnimation(board, boxGroup)


def gameWonAnimation(board):
    # flash the background color when the player has won
    coveredBoxes = generateRevealedBoxesData(True)
    color1 = LIGHTBGCOLOR
    color2 = BGCOLOR

    for i in range(13):
        color1, color2 = color2, color1 # swap colors
        Window.fill(color1)
        drawBoard(board, coveredBoxes)
        pygame.display.update()
        pygame.time.wait(300)


def hasWon(revealedBoxes):
    # Returns True if all the boxes have been revealed, otherwise False
    for i in revealedBoxes:
        if False in i:
            return False # return False if any boxes are covered.
    return True


if __name__ == '__main__':
    main()
