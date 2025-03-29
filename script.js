document.getElementById("matches").innerHTML = `
  <div class="header">
    <h1>⚽ HRTFScore.com</h1>
    <p>Live Scores Powered by FlashScore</p>
  </div>
  <iframe 
    src="https://www.flashscore.com/" 
    width="100%" 
    height="600px"
    style="border:none; border-radius: 10px;"
    allowfullscreen
  ></iframe>
  <div class="footer">
    <p>Updates every 2 minutes. Last refresh: ${new Date().toLocaleTimeString()}</p>
  </div>
`;

// Force-refresh every 2 minutes
setInterval(() => location.reload(), 120000);