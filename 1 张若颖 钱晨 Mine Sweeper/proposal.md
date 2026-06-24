# AP CSP Create Performance Task - Proposal

## Minesweeper Game

---

### 1. What is the purpose of your program? What problem does it solve or what need does it address? Who is the intended user?

The purpose of my program is to recreate the classic Minesweeper game using Python and the pygame library. Minesweeper is a puzzle game that has been around since the early days of personal computers, and it is one of the most well-known logic games ever made. I chose to build this game because it combines simple rules with deep strategic thinking, which makes it both fun and challenging. The game addresses the need for an engaging puzzle experience that helps players practice logical reasoning and deductive thinking. Unlike fast-paced action games, Minesweeper requires patience and careful thought, which I think is a nice change of pace. The intended users are students, puzzle enthusiasts, and anyone who enjoys classic computer games. My classmates are the main audience I had in mind, since many of us enjoy playing quick puzzle games during study breaks. The game offers three difficulty levels so that both beginners and experienced players can find a good challenge.

---

### 2. What input(s) does the user provide to the program? What output(s) or result(s) does the program produce?

The user provides input through the mouse and keyboard. The left mouse button is used to reveal a cell on the grid, which is the main way the player interacts with the game. The right mouse button is used to place or remove a flag on a cell that the player suspects contains a mine. The keyboard is used to switch between difficulty levels by pressing the 1, 2, or 3 keys for Easy, Medium, and Hard modes. The R key resets the game with the current difficulty setting.

The program produces several types of output. The main output is the visual game board, which displays a grid of cells that can be unrevealed, revealed with numbers, flagged, or shown as mines. Each number on a revealed cell is displayed in a different color to help the player quickly identify how many mines are nearby. The top bar of the screen shows the remaining mine count (total mines minus flags placed) and a timer that starts counting when the player makes their first click. When a mine is hit, an explosion sound effect plays and all mines are revealed on the board. A background music track plays throughout the game to create a relaxing atmosphere. When the game ends, the program displays either a "YOU WIN!" message with the completion time or a "GAME OVER" message.

---

### 3. What data will be stored in a data structure? How will it be used in the program? Why does using a data structure make the program easier to develop, maintain, or understand than using individual variables?

My program uses three separate two-dimensional lists (lists of lists) to store the game state. The first list is called `board`, which stores the mine layout and number values. Each cell in this list contains either -1 to represent a mine, or a number from 0 to 8 representing how many mines are adjacent to that cell. The second list is called `revealed`, which tracks whether each cell has been uncovered by the player. Each cell contains either True or False. The third list is called `flagged`, which tracks whether the player has placed a flag on each cell.

These lists are used throughout the program in many important ways. When the player clicks a cell, the program checks `board` to determine if it is a mine or a number, checks `revealed` to make sure it has not already been uncovered, and checks `flagged` to see if it is marked. When drawing the game screen, the program loops through all three lists simultaneously to decide how to render each cell. The `revealed` list is also used to check the win condition by counting how many cells have been uncovered.

Using two-dimensional lists is much more practical than using individual variables. A Medium difficulty game has a 16 by 16 grid, which means 256 cells. If I used separate variables like `cell_0_0`, `cell_0_1`, and so on, I would need 768 variables just for the three states. With lists, I can access any cell using `board[row][col]` and use loops to process the entire grid efficiently. Changing the grid size only requires changing the rows and columns numbers, without adding or removing any variables.

---

### 4. Describe one procedure you will write. How does this procedure help reduce complexity in your program?

One key procedure I wrote is `reveal_cell(board, revealed, flagged, row, col, rows, cols)`. This function takes seven parameters: the board data, the revealed state, the flagged state, the row and column of the cell to reveal, and the total number of rows and columns. When called, it first checks if the given position is within the grid boundaries and if the cell has already been revealed or flagged. If the cell is valid, it marks it as revealed. Then, if the cell has a value of 0 (meaning no adjacent mines), the function calls itself recursively for all eight neighboring cells. This creates a flood fill effect where clicking on an empty area automatically reveals all connected empty cells and their numbered borders.

This procedure greatly reduces complexity in my program. Without it, the recursive flood fill logic would need to be written directly in the main game loop, making the code much harder to read and debug. By encapsulating this logic in its own function, the main click handler can simply call `reveal_cell()` once and the entire chain of reveals happens automatically. The recursive design is elegant because it naturally handles the spreading pattern without needing to manually track which cells to check next. If I ever need to change how cells are revealed, I only need to modify this one function.

---

### 5. Where will your program use selection (if/else)? Where will your program use iteration (loops)?

My program uses selection (if/else statements) extensively throughout the code. When the player left-clicks a cell, the program first checks if the game is already over or won, and if so, ignores the click. It then checks if the cell is already revealed or flagged. On the very first click of a new game, an if statement detects this and triggers mine placement to ensure the first click is always safe. After revealing a cell, the program checks if `board[row][col]` equals -1 to determine if the player hit a mine. If it is a mine, the game ends with a loss. Otherwise, it reveals the cell and checks for a win condition. For right-clicks, the program uses if/else to check whether a cell is already revealed (and ignores the click if so), or toggles the flag state. The `reveal_cell` function uses if statements to check boundary conditions and whether a cell value is 0 to decide if it should recursively expand.

My program uses iteration (loops) in many places. The most important loop is the main game loop, a while loop that runs continuously and handles events, updates the timer, and redraws the screen every frame. The `calculate_numbers` function uses nested for loops to go through every cell in the grid, and for each cell, it uses another pair of nested loops to check all eight neighboring cells and count adjacent mines. The `reveal_cell` function uses nested for loops to iterate over the eight directions when performing the flood fill expansion. The `count_flags` function loops through the entire `flagged` list to count how many flags have been placed. The `check_win` function iterates through the `revealed` list to count uncovered cells. The board drawing code uses nested for loops to render every cell on screen with the correct appearance.
