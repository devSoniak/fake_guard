document.addEventListener('DOMContentLoaded', () => {
    // No feather init needed
});

async function verifyClaim() {
    const claimText = document.getElementById('claimInput').value.trim();
    if (!claimText) {
        alert("Please enter some text to verify.");
        return;
    }

    // UI State
    const loader = document.getElementById('loader');
    const resultContent = document.getElementById('resultContent');
    const resultPlaceholder = document.getElementById('resultPlaceholder');
    const verifyBtn = document.getElementById('verifyBtn');
    const btnText = document.getElementById('btnText');

    loader.classList.remove('hidden');
    // Hide previous results
    resultContent.classList.remove('visible');
    resultPlaceholder.classList.remove('hidden'); // Show placeholder or keep hidden?
    // Actually, maybe show a "Searching..." state in the right column?
    // For now, let's just show the loader in the button.
    
    verifyBtn.disabled = true;
    btnText.textContent = "Verifying...";

    try {
        const response = await fetch('/api/verify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: claimText })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        renderResults(data);
        
        resultPlaceholder.classList.add('hidden');
        resultContent.classList.add('visible');
        resultContent.classList.remove('hidden'); // Ensure it's not hidden by class if any

    } catch (error) {
        console.error('Error:', error);
        alert("An error occurred. Please check the console.");
    } finally {
        loader.classList.add('hidden');
        verifyBtn.disabled = false;
        btnText.textContent = "Verify Claim";
    }
}

function clearInput() {
    document.getElementById('claimInput').value = '';
    document.getElementById('resultContent').classList.remove('visible');
    document.getElementById('resultContent').classList.add('hidden');
    document.getElementById('resultPlaceholder').classList.remove('hidden');
}

function renderResults(data) {
    // 1. Verdict Title & Color
    const verdict = data.verdict || "UNVERIFIED";
    const sentiment = verdict.toLowerCase(); // real, fake, misleading, unverified
    
    const verdictTitle = document.getElementById('verdictTitle');
    verdictTitle.textContent = verdict;
    
    // Set colors on the container
    const verdictIconContainer = document.getElementById('verdictIconContainer');
    // Remove old classes
    verdictIconContainer.className = 'verdict-icon-container';
    
    // Add parent class to handle theme colors: .verdict-real .verdict-icon-container
    // I need to add the class to a parent of verdictIconContainer.
    // The parent is <div class="verdict-header">.
    const verdictHeader = verdictIconContainer.parentElement;
    verdictHeader.className = `verdict-header verdict-${sentiment}`;
    
    // 2. Icon
    const verdictIcon = document.getElementById('verdictIcon');
    let iconClass = 'fa-question';
    if (sentiment.includes('real')) iconClass = 'fa-check';
    else if (sentiment.includes('fake')) iconClass = 'fa-xmark'; // FontAwesome 6
    else if (sentiment.includes('misleading')) iconClass = 'fa-exclamation';
    
    verdictIcon.className = `fa-solid ${iconClass}`;
    
    // 3. Confidence
    const confidence = data.confidence || 0;
    document.getElementById('confidenceText').textContent = `${confidence}%`;
    document.getElementById('confidenceBar').style.width = `${confidence}%`;
    
    // 4. Texts
    document.getElementById('summaryText').textContent = data.summary || "No summary provided.";
    document.getElementById('detailedText').textContent = data.detailed_analysis || "No detailed analysis provided.";
    document.getElementById('adviceText').textContent = data.advice || "Verify sources independently.";

    // 5. Lists
    const redFlagsList = document.getElementById('redFlagsList');
    redFlagsList.innerHTML = '';
    if (data.red_flags && data.red_flags.length > 0) {
        data.red_flags.forEach(flag => {
            const li = document.createElement('li');
            li.textContent = flag;
            redFlagsList.appendChild(li);
        });
    } else {
        const li = document.createElement('li');
        li.textContent = "No significant red flags found.";
        li.style.color = "hsl(var(--muted-foreground))";
        li.style.listStyle = "none";
        redFlagsList.appendChild(li);
    }

    const newsList = document.getElementById('newsList');
    newsList.innerHTML = '';
    
    if (data.related_news && data.related_news.length > 0) {
        data.related_news.forEach(news => {
            const li = document.createElement('li');
            li.className = "card"; // re-use card style for list items? No, too big.
            li.style.border = "1px solid hsl(var(--border))";
            li.style.borderRadius = "var(--radius)";
            li.style.padding = "0.75rem";
            li.style.marginBottom = "0.5rem";
            li.style.backgroundColor = "transparent";

            // Title Link
            const titleLink = document.createElement('a');
            titleLink.href = news.link;
            titleLink.target = "_blank";
            titleLink.textContent = news.title;
            titleLink.style.display = "block";
            titleLink.style.fontWeight = "500";
            titleLink.style.color = "hsl(var(--foreground))";
            titleLink.style.textDecoration = "none";
            titleLink.onmouseover = () => titleLink.style.textDecoration = "underline";
            titleLink.onmouseout = () => titleLink.style.textDecoration = "none";
            
            li.appendChild(titleLink);

            // Meta Info
            const metaDiv = document.createElement('div');
            metaDiv.style.fontSize = "0.75rem";
            metaDiv.style.color = "hsl(var(--muted-foreground))";
            metaDiv.style.marginTop = "0.25rem";
            metaDiv.style.display = "flex";
            metaDiv.style.gap = "0.5rem";

            if (news.source) {
                const sourceSpan = document.createElement('span');
                sourceSpan.innerHTML = `<i class="fa-regular fa-newspaper"></i> ${news.source}`;
                metaDiv.appendChild(sourceSpan);
            }
            
            if (news.pubDate) {
                const dateSpan = document.createElement('span');
                // Format date nicely
                try {
                    const d = new Date(news.pubDate);
                    const dateStr = d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
                    dateSpan.innerHTML = `<i class="fa-regular fa-calendar"></i> ${dateStr}`;
                    metaDiv.appendChild(dateSpan);
                } catch (e) {
                    // ignore invalid date
                }
            }
            
            li.appendChild(metaDiv);
            newsList.appendChild(li);
        });
    } else {
         const li = document.createElement('li');
        li.textContent = "No related news articles found.";
        li.style.color = "hsl(var(--muted-foreground))";
        newsList.appendChild(li); 
    }
}
