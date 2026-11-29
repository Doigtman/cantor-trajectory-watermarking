param([string]$out)
Add-Type -AssemblyName System.Speech
New-Item -ItemType Directory -Force $out | Out-Null
$fr = @(
 "Bonjour, je m'appelle Claire et j'enregistre ce message le mardi quatre mars, vers dix heures du matin. Je confirme que je serai présente à la réunion de jeudi, mais je ne pourrai pas rester après midi.",
 "Le rapport financier montre une hausse de douze pour cent du chiffre d'affaires, portée principalement par les ventes à l'export. Les coûts de production restent stables, malgré l'augmentation du prix de l'énergie.",
 "Attention, le train à destination de Lyon partira avec un retard d'environ vingt minutes. Nous vous prions de nous excuser pour la gêne occasionnée, et vous remercions de votre patience.",
 "J'ai bien reçu votre courrier du quinze janvier. Après vérification, je vous confirme que le paiement de trois cent quarante euros a été effectué le jour même, par virement bancaire.",
 "Il était une fois, dans un petit village au bord de la mer, un pêcheur qui ne sortait jamais sans son vieux chapeau rouge. Un matin, le vent emporta le chapeau loin au-dessus des vagues.",
 "Je témoigne avoir vu la voiture grise quitter le parking à vingt-deux heures trente. Le conducteur portait une veste sombre, et il n'a pas allumé ses phares avant d'atteindre la route.",
 "Pour préparer la pâte, mélangez deux cents grammes de farine avec trois oeufs, puis ajoutez progressivement un demi-litre de lait, en fouettant pour éviter les grumeaux.",
 "La séance est ouverte. L'ordre du jour appelle la discussion du projet de loi relatif à la protection des données personnelles, et l'examen des amendements déposés en commission."
)
$en = @(
 "This is a recorded statement made on the twelfth of May. I confirm that I did not authorize the transfer, and I would like the transaction to be cancelled as soon as possible.",
 "Welcome to the quarterly update. Revenue grew by eight percent, while operating costs fell slightly, thanks to the new logistics contract signed in the spring.",
 "The weather today will be mostly sunny in the morning, with clouds building in the afternoon and a chance of light rain in the evening, especially near the coast.",
 "Please leave your message after the tone. If this is an emergency, hang up and dial the local emergency number, or press zero to speak with the operator on duty."
)
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$i = 0
foreach ($t in $fr) { $i++; $s.SelectVoice("Microsoft Hortense Desktop"); $s.Rate = ($i % 3) - 1; $s.SetOutputToWaveFile("$out\fr$i.wav"); $s.Speak($t) }
$i = 0
foreach ($t in $en) { $i++; $s.SelectVoice("Microsoft Zira Desktop"); $s.Rate = ($i % 3) - 1; $s.SetOutputToWaveFile("$out\en$i.wav"); $s.Speak($t) }
$s.SetOutputToNull()
$s.Dispose()
