(() => {
  const root = document.querySelector('#ai-game');
  if (!root) return;
  const cells = [...document.querySelectorAll('.cell')];
  const message = document.querySelector('#game-message');
  const difficulty = document.querySelector('#difficulty');
  const scores = { human: 0, ai: 0, draw: 0 };
  let board = Array(9).fill(''), playing = true;
  const wins = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
  const result = () => { for (const line of wins) { const [a,b,c] = line; if (board[a] && board[a] === board[b] && board[a] === board[c]) return { winner: board[a], line }; } return board.every(Boolean) ? { winner: 'draw', line: [] } : null; };
  const draw = () => cells.forEach((cell, i) => { cell.textContent = board[i]; cell.className = `cell ${board[i] ? board[i].toLowerCase() : ''}`; });
  const updateScores = () => { document.querySelector('#human-score').textContent=scores.human; document.querySelector('#ai-score').textContent=scores.ai; document.querySelector('#draw-score').textContent=scores.draw; };
  const finish = async (outcome) => { playing = false; const r = result(); if (r.line) r.line.forEach(i => cells[i].classList.add('winner')); let value, label; if (outcome === 'X') { value='win';label='YOU WIN!';scores.human++; } else if(outcome === 'O') { value='loss';label='AI WINS';scores.ai++; } else { value='draw';label='DRAW GAME';scores.draw++; } message.innerHTML=`${label} <span>·</span> NEW ROUND?`; updateScores(); try { await fetch(root.dataset.resultUrl,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({result:value})}); } catch (_) {} };
  const check = () => { const r=result(); if(r) { finish(r.winner); return true; } return false; };
  const aiTurn = async () => { message.innerHTML='AI IS THINKING <span>·</span> PLEASE WAIT'; try { const response=await fetch(root.dataset.moveUrl,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({board,difficulty:difficulty.value})}); const data=await response.json(); if(!response.ok) throw Error(data.error); board[data.move]='O';draw();check(); if(playing) message.innerHTML='YOUR TURN <span>·</span> PLAY X'; } catch (_) { message.textContent='Unable to reach the AI. Start a new round.'; playing=false; } };
  cells.forEach((cell,i)=>cell.addEventListener('click',async()=>{if(!playing||board[i])return;board[i]='X';draw();if(!check())await aiTurn();}));
  document.querySelector('#restart').addEventListener('click',()=>{board=Array(9).fill('');playing=true;draw();message.innerHTML='YOUR TURN <span>·</span> PLAY X';});
})();
