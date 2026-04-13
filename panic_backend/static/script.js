document.getElementById('panic-btn').onclick = async function() {
    document.getElementById('panic-btn').style.display = 'none';
    document.getElementById('main-content').style.display = 'block';
    // Start panic mode
    const res = await fetch('/start_panic', {method: 'POST'});
    const data = await res.json();
    startMeditation(data.meditation_duration, data.gap_duration, data.techniques, data.soothing_sound);
};

function startMeditation(duration, gap, techniques, soothingSound) {
    let timer = duration;
    const timerDiv = document.getElementById('meditation-timer');
    const breathText = document.getElementById('breath-text');
    document.getElementById('meditation-section').style.display = 'block';
    document.getElementById('gap-section').style.display = 'none';
    document.getElementById('grounding-section').style.display = 'none';
    document.getElementById('soothing-section').style.display = 'none';

    // Breath intervals (in seconds)
    const breathIn = 4;
    const breathOut = 6;
    let breathPhases = [
        {text: 'Breathe in', duration: breathIn, scale: 1.15},
        {text: 'Breathe out', duration: breathOut, scale: 0.85}
    ];
    let phaseIdx = 0;
    let phaseTimeout = null;
    let meditationActive = true;

    const circles = [
        document.querySelector('.circle1'),
        document.querySelector('.circle2'),
        document.querySelector('.circle3')
    ];

    function setCircleScale(scale) {
        circles.forEach((c, i) => {
            c.style.transform = `translate(-50%, -50%) scale(${scale + i*0.05})`;
        });
    }

    function speakBreath(text, cb) {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
            const msg = new SpeechSynthesisUtterance(text);
            msg.rate = 0.95;
            msg.pitch = 1;
            msg.onend = cb;
            window.speechSynthesis.speak(msg);
        } else if (cb) {
            setTimeout(cb, 100);
        }
    }

    function nextBreathPhase() {
        if (!meditationActive) return;
        breathText.textContent = breathPhases[phaseIdx].text;
        setCircleScale(breathPhases[phaseIdx].scale);
        speakBreath(breathPhases[phaseIdx].text, () => {
            if (!meditationActive) return;
            phaseTimeout = setTimeout(() => {
                if (!meditationActive) return;
                phaseIdx = (phaseIdx + 1) % breathPhases.length;
                nextBreathPhase();
            }, breathPhases[phaseIdx].duration * 1000);
        });
    }

    // Start first phase
    breathText.textContent = breathPhases[phaseIdx].text;
    setCircleScale(breathPhases[phaseIdx].scale);
    speakBreath(breathPhases[phaseIdx].text, () => {
        if (!meditationActive) return;
        phaseTimeout = setTimeout(() => {
            if (!meditationActive) return;
            phaseIdx = (phaseIdx + 1) % breathPhases.length;
            nextBreathPhase();
        }, breathPhases[phaseIdx].duration * 1000);
    });

    timerDiv.textContent = `${Math.floor(timer/60)}:${(timer%60).toString().padStart(2,'0')}`;
    const interval = setInterval(() => {
        timer--;
        timerDiv.textContent = `${Math.floor(timer/60)}:${(timer%60).toString().padStart(2,'0')}`;
        if (timer <= 0) {
            clearInterval(interval);
            meditationActive = false;
            window.speechSynthesis.cancel();
            if (phaseTimeout) clearTimeout(phaseTimeout);
            startGap(gap, () => startGrounding(techniques, soothingSound, 0), 'Get Ready for Grounding');
        }
    }, 1000);
}

function startGap(gap, nextFn, label) {
    gap = 3; // Force all gaps to 3 seconds
    let timer = gap;
    const timerDiv = document.getElementById('gap-timer');
    document.getElementById('meditation-section').style.display = 'none';
    document.getElementById('gap-section').style.display = 'block';
    document.getElementById('grounding-section').style.display = 'none';
    document.getElementById('soothing-section').style.display = 'none';
    document.querySelector('#gap-section h2').textContent = label || 'Get Ready for Grounding';
    timerDiv.textContent = timer;
    const interval = setInterval(() => {
        timer--;
        timerDiv.textContent = timer;
        if (timer <= 0) {
            clearInterval(interval);
            nextFn();
        }
    }, 1000);
}

function startGrounding(techniques, soothingSound, idx) {
    if (idx >= techniques.length) {
        playSoothing(soothingSound);
        return;
    }
    const technique = techniques[idx];
    showTechniqueAllSteps(technique, soothingSound, techniques, idx, () => {
        // After a technique, show a 3s gap before next technique
        if (idx < techniques.length - 1) {
            startGap(3, () => startGrounding(techniques, soothingSound, idx + 1), 'Get Ready for Next Technique');
        } else {
            playSoothing(soothingSound);
        }
    });
}


// Show all steps at once, and YouTube video below
function showTechniqueAllSteps(technique, soothingSound, techniques, techniqueIdx, onComplete) {
    document.getElementById('meditation-section').style.display = 'none';
    document.getElementById('gap-section').style.display = 'none';
    document.getElementById('grounding-section').style.display = 'block';
    document.getElementById('soothing-section').style.display = 'none';
    const textDiv = document.getElementById('technique-text');
    const timerDiv = document.getElementById('grounding-timer');
    const ytDiv = document.getElementById('technique-youtube');
    const ytEmbedDiv = document.getElementById('technique-youtube-embed');
    // Show all steps as a list
    let stepsHtml = `<b>${technique.name}</b><br><ol>`;
    for (let i = 0; i < technique.steps.length; i++) {
        stepsHtml += `<li>${technique.steps[i]}</li>`;
    }
    stepsHtml += '</ol>';
    textDiv.innerHTML = stepsHtml;
    // Show YouTube video if present
    if (technique.youtube) {
        const embedUrl = convertToEmbed(technique.youtube);
    
        ytEmbedDiv.innerHTML = `
            <iframe 
                id="ytplayer"
                width="320" 
                height="180" 
                src="${embedUrl}?enablejsapi=1"
                frameborder="0"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowfullscreen>
            </iframe>`;
    } else {
        ytEmbedDiv.innerHTML = '';
    }
    // Wait for YouTube video to finish before allowing to continue
    if (technique.youtube) {
        // Use YouTube IFrame API to detect end
        function setupPlayer() {
            let player = new YT.Player('ytplayer', {
                events: {
                    'onStateChange': function(event) {
                        if (event.data === YT.PlayerState.ENDED) {
                            onComplete();
                        }
                    }
                }
            });
        }
        if (!window.YT) {
            let tag = document.createElement('script');
            tag.src = "https://www.youtube.com/iframe_api";
            let firstScriptTag = document.getElementsByTagName('script')[0];
            firstScriptTag.parentNode.insertBefore(tag, firstScriptTag);
            window.onYouTubeIframeAPIReady = setupPlayer;
        } else if (window.YT && window.YT.Player) {
            setupPlayer();
        }
    } else {
        // If no video, wait 3 seconds then continue
        setTimeout(onComplete, 3000);
    }
    // Hide timer (not needed when showing all steps)
    timerDiv.style.display = 'none';
}

function playSoothing(soothingSound) {
    document.getElementById('meditation-section').style.display = 'none';
    document.getElementById('gap-section').style.display = 'none';
    document.getElementById('grounding-section').style.display = 'none';
    document.getElementById('soothing-section').style.display = 'block';
    document.getElementById('game-section').style.display = 'none';
    const audio = document.getElementById('soothing-audio');
    audio.pause();
    audio.currentTime = 0;
    audio.src = soothingSound;
    audio.load();
    // Try to force autoplay (may require user interaction in some browsers)
    setTimeout(() => {
        const playPromise = audio.play();
        if (playPromise !== undefined) {
            playPromise.catch((err) => {
                // If autoplay fails, show a message or fallback
                console.log('Autoplay failed:', err);
            });
        }
    }, 100);
    // When audio ends, start the game section
    audio.onended = () => {
        showGameSection();
    };
}

// Memory Game Logic
function showGameSection() {
    document.getElementById('meditation-section').style.display = 'none';
    document.getElementById('gap-section').style.display = 'none';
    document.getElementById('grounding-section').style.display = 'none';
    document.getElementById('soothing-section').style.display = 'none';
    document.getElementById('game-section').style.display = 'block';
    startMemoryGame();
}

function startMemoryGame() {
    const gameContent = document.getElementById('game-content');
    const restartBtn = document.getElementById('game-restart-btn');
    const gameSection = document.getElementById('game-section');
    const endingVideoSection = document.getElementById('ending-video-section');
    restartBtn.style.display = 'none';
    // More cute/good emojis for the memory game (10 pairs, 20 cards)
    const emojis = ['🐶','🌸','🍩','🦄','🦊','🍉','🐱','🌻','🍦','🐧','🍓','🦋','🐥','🍔','🐼','🍕','🐰','🍪','🦙','🍭','🐢','🍎','🐮','🍇','🐨','🍒','🦁','🍔','🐯','🍪'];
    // Pick 10 random emojis for each game
    const selected = shuffle(emojis).slice(0,10);
    let cards = [...selected, ...selected]; // 10 pairs, 20 cards
    cards = shuffle(cards);
    let flipped = [];
    let matched = [];
    let lock = false;
    let score = 0;
    let html = '<div class="memory-board" style="display:grid;grid-template-columns:repeat(5,60px);gap:10px;justify-content:center;">';
    for (let i = 0; i < 20; i++) {
        html += `<div class="memory-card" data-idx="${i}" style="width:60px;height:80px;background:#e0e7ef;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:2rem;cursor:pointer;user-select:none;box-shadow:0 2px 8px #0001;">❓</div>`;
    }
    html += '</div>';
    html += '<div id="game-score" style="margin-top:15px;font-size:1.2rem;color:#0077ff;">Score: 0</div>';
    gameContent.innerHTML = html;
    const cardEls = document.querySelectorAll('.memory-card');
    cardEls.forEach(card => {
        card.onclick = function() {
            if (lock) return;
            const idx = parseInt(card.getAttribute('data-idx'));
            if (flipped.includes(idx) || matched.includes(idx)) return;
            card.textContent = cards[idx];
            card.style.background = '#b2f7ef';
            flipped.push(idx);
            if (flipped.length === 2) {
                lock = true;
                setTimeout(() => {
                    const [i1, i2] = flipped;
                    if (cards[i1] === cards[i2]) {
                        matched.push(i1, i2);
                        cardEls[i1].style.background = '#a8edea';
                        cardEls[i2].style.background = '#a8edea';
                        score += 5;
                        document.getElementById('game-score').textContent = 'Score: ' + score;
                        if (matched.length === 20) {
                            // Show congratulation message and score, then after 2s show video
                            gameContent.innerHTML = `<h3>Congratulations! You matched all pairs!</h3><div style='font-size:1.3rem;color:#0077ff;margin-top:10px;'>Your Score: ${score}</div>`;
                            restartBtn.style.display = 'none';
                            setTimeout(() => {
                                gameSection.style.display = 'none';
                                endingVideoSection.style.display = 'flex';
                                const endingVideo = document.getElementById('ending-video');
                                // Force reload of video in case of browser caching
                                endingVideo.pause();
                                endingVideo.removeAttribute('src');
                                endingVideo.load();
                                endingVideo.querySelector('source').setAttribute('src', '/static/ending.mp4');
                                endingVideo.load();
                                endingVideo.currentTime = 0;
                                // Try to play (may require user interaction)
                                const playPromise = endingVideo.play();
                                if (playPromise !== undefined) {
                                    playPromise.catch(() => {});
                                }
                                endingVideo.onended = function() {
                                    document.getElementById('main-content').style.display = 'none';
                                    alert('Session complete!');
                                };
                            }, 2000);
                        }
                    } else {
                        cardEls[i1].textContent = '❓';
                        cardEls[i2].textContent = '❓';
                        cardEls[i1].style.background = '#e0e7ef';
                        cardEls[i2].style.background = '#e0e7ef';
                    }
                    flipped = [];
                    lock = false;
                }, 800);
            }
        };
    });
    restartBtn.onclick = startMemoryGame;
}

function shuffle(arr) {
    for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
}
function convertToEmbed(url) {
    if (!url) return "";

    let videoId = "";

    if (url.includes("v=")) {
        videoId = url.split("v=")[1].split("&")[0];
    } else if (url.includes("youtu.be/")) {
        videoId = url.split("youtu.be/")[1];
    } else if (url.includes("embed/")) {
        return url;
    }

    return videoId ? `https://www.youtube.com/embed/${videoId}` : "";
}
