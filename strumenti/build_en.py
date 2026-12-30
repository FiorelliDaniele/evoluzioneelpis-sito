#!/usr/bin/env python3
"""Genera prenotazioni/en.html (versione inglese) da prenotazioni/index.html.

Uso:  python3 strumenti/build_en.py
Ogni testo italiano dell'elenco deve esistere nella pagina italiana: se una frase
è stata cambiata in index.html lo script si ferma e indica quale, così la
traduzione va aggiornata insieme. L'area amministratore resta solo in italiano
(la versione inglese rimanda a index.html#admin) e i valori salvati nel foglio
(tipologie, temi, lingue, pagamenti) restano in italiano: si traducono solo le etichette.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'prenotazioni', 'index.html')
DST = os.path.join(ROOT, 'prenotazioni', 'en.html')

# Etichette dei valori salvati e messaggi del server (restano in italiano nel foglio)
TLD = {
    # tipologie / lingue / temi
    'Italiano': 'Italian', 'Inglese': 'English', 'Spagnolo': 'Spanish', 'Polacco': 'Polish', 'Tedesco': 'German',
    'Parrocchia': 'Parish', 'Scuola': 'School', 'Cresimandi / Comunioni': 'Confirmation / First Communion group',
    'Gruppo giovani': 'Youth group', 'Altro': 'Other', 'Privati': 'Private visitors', 'Gruppo parrocchiale': 'Parish group',
    'Associazione': 'Association', 'Agenzia viaggi': 'Travel agency', 'Altra lingua (da concordare)': 'Other language (to be agreed)',
    'La Spogliazione di San Francesco': 'The Renunciation of Saint Francis',
    "San Carlo Acutis, l'autostrada per il Cielo": 'Saint Carlo Acutis, the highway to Heaven',
    'San Francesco e San Carlo Acutis': 'Saint Francis and Saint Carlo Acutis', 'Da concordare': 'To be agreed',
    # pagamenti
    'Offerta libera in loco': 'Free-will offering on site', 'Offerta online con carta': 'Online offering by card',
    'Pagamento presso il Museo il giorno della visita': 'Payment at the Museum on the day of the visit',
    'Pagamento anticipato con carta di credito': 'Advance payment by credit card',
    'Pagamento in loco presso la segreteria': 'Payment on site at the office', 'Secondo il percorso scelto': 'According to the chosen programme',
    # errori del server
    'Errore del server': 'Server error', 'Richiesta non valida': 'Invalid request', 'Servizio non valido': 'Invalid service',
    'Le prenotazioni per questo servizio non sono ancora attive.': 'Bookings for this service are not open yet.',
    'Data o orario non validi': 'Invalid date or time', 'La data scelta non è più prenotabile': 'The chosen date can no longer be booked',
    'Numero di persone non valido': 'Invalid number of people', 'Dati del referente incompleti': 'Group leader details are incomplete',
    'Indica provincia, CAP e nazione': 'Please enter province/state, postcode and country',
    "Scegli il tema dell'incontro": 'Please choose the theme of the meeting', 'Scegli la lingua della visita': 'Please choose the language of the visit',
    'Le Sante Messe sono prenotabili solo se il gruppo ha il proprio Celebrante: indica i suoi dati.': 'Holy Masses can only be booked if the group has its own celebrant: please enter his details.',
    "Dati dell'agenzia incompleti": 'Travel agency details are incomplete',
    'Nel frattempo i posti di questo orario si sono esauriti: scegli un altro orario.': 'In the meantime the places for this time have been taken: please choose another time.',
    'Il file del celebret supera i 2 MB.': 'The celebret file is larger than 2 MB.',
    'Compila tutti i campi obbligatori della scheda.': 'Please fill in all the required fields of the form.',
    'Numero di alunni o di accompagnatori non valido.': 'Invalid number of pupils or accompanying adults.',
    "Scegli almeno un'attività didattica.": 'Please choose at least one educational activity.',
    'Per questo servizio la modifica online non è disponibile.': 'Online changes are not available for this service.',
    'La prenotazione è annullata.': 'This booking has been cancelled.',
    'Non ci sono posti disponibili per modificare il numero dei partecipanti.': 'There are no places available to change the number of participants.',
    'Modifica non disponibile.': 'Change not available.',
}
# messaggi del server con numeri o telefono: [regex, sostituzione]
TLR = [
    [r'^Il numero minimo di persone è (\d+)$', 'The minimum number of people is $1'],
    [r'^La visita va prenotata almeno (\d+) giorni prima\.$', 'The visit must be booked at least $1 days in advance.'],
    [r"^La scheda va inviata almeno (\d+) giorni prima della data dell'attività\.$", 'The form must be sent at least $1 days before the date of the activity.'],
    [r'^Link non valido\. Per modifiche contatta la Segreteria allo (.+)\.$', 'Invalid link. For changes please contact the Office on +39 $1.'],
    [r'^Puoi indicare da (\d+) a (\d+) partecipanti\.$', 'You can enter from $1 to $2 participants.'],
    [r'^Le modifiche online sono possibili fino al giorno precedente la celebrazione\. Contatta la Segreteria allo (.+)\.$', 'Online changes are possible until the day before the celebration. Please contact the Office on +39 $1.'],
    [r'^In questo orario la Sala della Spogliazione è occupata: possono essere accolti al massimo (\d+) partecipanti\. Scegli un altro orario\.$', 'At this time the Hall of the Renunciation is in use: at most $1 participants can be welcomed. Please choose another time.'],
]

def js(v):
    import json
    return json.dumps(v, ensure_ascii=False)

PAIRS = [
    # --- impostazioni di lingua
    ('<html lang="it">', '<html lang="en">'),
    ('<title>Prenotazioni Santuario Spogliazione</title>', '<title>Bookings · Shrine of the Renunciation, Assisi</title>'),
    ('<input type="checkbox" id="sP"><span>Ho letto l\'informativa sul trattamento dei dati personali (Reg. UE 2016/679) e acconsento al trattamento per la gestione della prenotazione.',
     '<input type="checkbox" id="sP"><span>I have read the privacy notice (EU Regulation 2016/679) and I consent to the processing of my data to manage the booking.'),
    ("const LANG='it',", "const LANG='en',"),
    ("const TL=s=>s;/* etichette dei valori salvati (nella versione inglese diventa una traduzione) */",
     "const TLD=" + js(TLD) + ",TLR=" + js(TLR) + ";const TL=s=>{if(s==null)return s;if(TLD[s])return TLD[s];for(const [re,to] of TLR){const m=new RegExp(re).exec(s);if(m)return to.replace(/\\$(\\d)/g,(_,i)=>m[i])}return s};"),
    ('<a href="en.html" class="lng" id="lngSw" hreflang="en" lang="en">English</a>', '<a href="index.html" class="lng" id="lngSw" hreflang="it" lang="it">Italiano</a>'),
    ('<a href="#admin" class="adm">Area amministratore</a>', '<a href="index.html#admin" class="adm" lang="it">Area amministratore</a>'),
    # --- testata, piè di pagina, finestre
    ('title="Sito del Santuario della Spogliazione (si apre in una nuova scheda)" aria-label="Sito del Santuario della Spogliazione (si apre in una nuova scheda)"',
     'title="Website of the Shrine of the Renunciation (opens in a new tab)" aria-label="Website of the Shrine of the Renunciation (opens in a new tab)"'),
    ('<small>Assisi · Prenotazioni</small>', '<small>Assisi · Bookings</small>'),
    ('<nav aria-label="Servizi"><a href="#messe">Messe</a><a href="#catechesi">Catechesi</a><a href="#porta">Porta Antico Episcopio</a><a href="#museo">Museo della Memoria</a>',
     '<nav aria-label="Services"><a href="#messe">Holy Masses</a><a href="#catechesi">Catechesis</a><a href="#porta">Gate of the Old Bishop\'s Palace</a><a href="#museo">Museum of Memory</a>'),
    ('<span>Santuario della Spogliazione · Piazza del Vescovado, Assisi (PG)</span>', '<span>Shrine of the Renunciation (Santuario della Spogliazione) · Piazza del Vescovado, Assisi (PG)</span>'),
    ('<span id="protoNote">Prototipo: orari, posti, prezzi e contatti sono segnaposto da confermare.</span>', '<span id="protoNote">Prototype: times, places, prices and contacts are placeholders.</span>'),
    ('<h3 id="mdT">Email inviata</h3><button class="x" id="mdX" aria-label="Chiudi">', '<h3 id="mdT">Email sent</h3><button class="x" id="mdX" aria-label="Close">'),
    ('<h3 id="dlgT">Seleziona orario</h3><button class="x" id="dlgX" aria-label="Chiudi">', '<h3 id="dlgT">Choose a time</h3><button class="x" id="dlgX" aria-label="Close">'),
    # --- Sante Messe
    ('t:"Sante Messe",sub:"Prenotazione <b>Santa Messa</b> per gruppi"', 't:"Holy Masses",sub:"Booking a <b>Holy Mass</b> for groups"'),
    ('bullets:["Per gruppi di pellegrini e parrocchie","Solo con il proprio Celebrante","Gruppi fino a 160 persone"]', 'bullets:["For pilgrim groups and parishes","Only with your own celebrant","Groups of up to 160 people"]'),
    ('desc:"Partecipa o celebra una Santa Messa nel Santuario dove Francesco si spogliò di tutto davanti al Vescovo e dove sono custodite le spoglie mortali di San Carlo Acutis."',
     'desc:"Attend or celebrate Holy Mass in the Shrine where Francis stripped himself of everything before the Bishop, and where the mortal remains of Saint Carlo Acutis are kept."'),
    ('info:"La prenotazione garantisce i posti al gruppo. I sacerdoti che desiderano concelebrare o presiedere devono presentare il celebret in sacrestia."',
     'info:"The booking guarantees the places for the group. Priests who wish to concelebrate or preside must present their celebret in the sacristy."'),
    ('''rules:'<b class="hl">Le Sante Messe sono prenotabili solo se il gruppo ha il proprio Celebrante.</b>Presentarsi 10 minuti prima. La celebrazione dura al massimo 40 minuti. Durante la celebrazione è vietato scattare foto.\'''',
     '''rules:'<b class="hl">Holy Masses can only be booked if the group has its own celebrant.</b>Please arrive 10 minutes early. The celebration lasts at most 40 minutes. Taking photos during the celebration is not allowed.\''''),
    ('warn:"Ogni celebrazione può accogliere al massimo 160 persone prenotate."', 'warn:"Each celebration can welcome at most 160 booked people."'),
    ('mailRules:["La celebrazione ha una durata massima di 40 minuti.","Vi chiediamo di presentarvi in Santuario 10 minuti prima dell\'orario prenotato.","Dopo la celebrazione vi preghiamo di conservare un clima di silenzio e raccoglimento.","Eventuali variazioni del numero dei partecipanti non comunicate (entro il giorno precedente) potranno pregiudicare l\'accoglienza in Chiesa."]',
     'mailRules:["The celebration lasts at most 40 minutes.","Please arrive at the Shrine 10 minutes before the booked time.","After the celebration please keep an atmosphere of silence and recollection.","Changes in the number of participants not notified (by the day before) may compromise your welcome in the church."]'),
    ('mailAvviso:"Si raccomanda la puntualità degli orari e il rispetto dei tempi concessi, al fine di evitare sovrapposizioni con le prenotazioni successive."',
     'mailAvviso:"Please be punctual and keep to the time allowed, so as to avoid overlapping with the following bookings."'),
    ('third:"Lingua della celebrazione"', 'third:"Language of the celebration"'),
    # --- Catechesi
    ('t:"Catechesi",sub:"Incontro di <b>catechesi</b> per gruppi"', 't:"Catechesis",sub:"<b>Catechesis</b> meeting for groups"'),
    ('bullets:["Per parrocchie, scuole, cresimandi e giovani","Durata circa 30 minuti","Un solo gruppo per orario, fino a 100 persone"]',
     'bullets:["For parishes, schools, confirmation and youth groups","About 30 minutes","One group per time slot, up to 100 people"]'),
    ('desc:"Un incontro guidato da un frate o da un catechista sul gesto della Spogliazione di San Francesco e sulla testimonianza di San Carlo Acutis."',
     'desc:"A meeting led by a friar or a catechist on Saint Francis\' act of renunciation and on the witness of Saint Carlo Acutis."'),
    ('rules:"Il gruppo deve essere accompagnato da almeno un responsabile maggiorenne. Non è richiesto alcun biglietto: è gradita un\'offerta libera."',
     'rules:"The group must be accompanied by at least one adult leader. No ticket is required: a free-will offering is welcome."'),
    ('warn:"Per gruppi superiori alle 100 persone occorre contattare la Segreteria allo 075.6971311."', 'warn:"For groups of more than 100 people please contact the Office on +39 075.6971311."'),
    ('''<label class="l" for="x1">Tema dell\\'incontro <span class="req">*</span></label><select id="x1"><option value="">Seleziona</option><option>La Spogliazione di San Francesco</option><option>San Carlo Acutis, l\\'autostrada per il Cielo</option><option>San Francesco e San Carlo Acutis</option><option>Da concordare</option></select>''',
     '''<label class="l" for="x1">Theme of the meeting <span class="req">*</span></label><select id="x1"><option value="">Select</option><option value="La Spogliazione di San Francesco">The Renunciation of Saint Francis</option><option value="San Carlo Acutis, l\\'autostrada per il Cielo">Saint Carlo Acutis, the highway to Heaven</option><option value="San Francesco e San Carlo Acutis">Saint Francis and Saint Carlo Acutis</option><option value="Da concordare">To be agreed</option></select>'''),
    ('mailTesto:["Il punto di incontro con il frate o il volontario che vi farà la catechesi è situato nella piazzetta interna del Vescovado (davanti alle statue di San Carlo e San Francesco).", "La Catechesi si terrà in Chiesa o nei locali attigui alla Chiesa a seconda del numero dei partecipanti e delle sovrapposizioni con eventuali celebrazioni o eventi.", "È importante la puntualità. Ti chiediamo pertanto di arrivare 10 minuti prima dell\'orario indicato.", "Presenta questo codice all\'ingresso."]',
     'mailTesto:["The meeting point with the friar or volunteer who will lead the catechesis is in the inner courtyard of the Bishop\'s Palace (in front of the statues of Saint Carlo and Saint Francis).", "The catechesis will take place in the church or in the rooms next to it, depending on the number of participants and on any celebrations or events at the same time.", "Punctuality is important. Please arrive 10 minutes before the time shown.", "Please show this code at the entrance."]'),
    ('third:"Tipologia di gruppo"', 'third:"Type of group"'),
    # --- Porta
    ('off:"Le prenotazioni per la visita alla Porta dell\'Antico Episcopio saranno attive nelle prossime settimane.",t:"Porta dell\'Antico Episcopio",sub:"Visita guidata alla <b>Porta dell\'Antico Episcopio</b>"',
     'off:"Bookings for the visit to the Gate of the Old Bishop\'s Palace will open in the coming weeks.",t:"Gate of the Old Bishop\'s Palace",sub:"Guided visit to the <b>Gate of the Old Bishop\'s Palace</b>"'),
    ('bullets:["Visita guidata di circa 30 minuti","Turni ogni mezz\'ora","Massimo 25 persone per turno"]', 'bullets:["Guided visit of about 30 minutes","Visits every half hour","At most 25 people per visit"]'),
    ('desc:"Il luogo dell\'antico palazzo vescovile dove avvenne la Spogliazione: la porta, le mura medievali e la storia dell\'episcopio."',
     'desc:"The site of the old bishop\'s palace where the Renunciation took place: the gate, the medieval walls and the history of the palace."'),
    ('info:"La visita parte dal cortile del Vescovado. Ridotto per under 18, over 65 e gruppi parrocchiali."', 'info:"The visit starts from the courtyard of the Bishop\'s Palace."'),
    ('rules:"Il percorso include gradini e pavimentazione irregolare. Segnalare in anticipo partecipanti con disabilità."', 'rules:"The route includes steps and uneven paving. Please tell us in advance about participants with disabilities."'),
    ('warn:"Ogni turno non può superare le 25 persone: i gruppi più numerosi devono prenotare più turni consecutivi."', 'warn:"Each visit cannot exceed 25 people: larger groups must book several consecutive visits."'),
    ('third:"Lingua della visita",thirdOpt:["Italiano","Inglese"]', 'third:"Language of the visit",thirdOpt:["Italiano","Inglese"]'),
    # --- Museo
    ('off:"Le prenotazioni per il Museo della Memoria non sono ancora attive.",t:"Museo della Memoria",sub:"Visita guidata al <b>Museo della Memoria</b> · Assisi 1943–1944"',
     'off:"Bookings for the Museum of Memory are not open yet.",t:"Museum of Memory",sub:"Guided visit to the <b>Museum of Memory</b> · Assisi 1943–1944"'),
    ('bullets:["Visita guidata · 7 € a persona","Da prenotare almeno 2 giorni prima","Percorsi didattici per le scuole"]', 'bullets:["Guided visit · €7 per person","Book at least 2 days in advance","Educational programmes for schools"]'),
    ('desc:"Il Museo della Memoria racconta come, tra il 1943 e il 1944, il vescovo Nicolini, don Aldo Brunacci, religiosi e cittadini di Assisi nascosero e salvarono gli ebrei. È allestito negli scantinati del Vescovado, proprio dove furono nascosti."',
     'desc:"The Museum of Memory tells how, in 1943 and 1944, Bishop Nicolini, Fr Aldo Brunacci, religious and citizens of Assisi hid and saved the Jews. It is set up in the cellars of the Bishop\'s Palace, exactly where they were hidden."'),
    ('info:"Orari del Museo: dal lunedì al venerdì 9.30–17.00, sabato e domenica 11.00–17.00. Per le scuole ci sono percorsi didattici dedicati: <a href=\\"#scuole\\">vedi la pagina Scuole</a>."',
     'info:"Museum opening hours: Monday to Friday 9.30am–5pm, Saturday and Sunday 11am–5pm. Schools have dedicated educational programmes: <a href=\\"#scuole\\">see the Schools page</a>."'),
    ('rules:"La visita guidata va prenotata almeno due giorni prima. Costo: 7 € a persona, da pagare al Museo il giorno della visita. Vietato mangiare all\'interno delle sale."',
     'rules:"The guided visit must be booked at least two days in advance. Price: €7 per person, paid at the Museum on the day of the visit. Eating inside the rooms is not allowed."'),
    ('warn:"Ogni turno può accogliere al massimo 30 persone. Le scuole devono usare il <a href=\\"#scuole\\">modulo dedicato</a>."', 'warn:"Each visit can welcome at most 30 people. Schools must use the <a href=\\"#scuole\\">dedicated form</a>."'),
    ('''<label class="l" for="x1">Lingua della visita <span class="req">*</span></label><select id="x1"><option value="">Seleziona</option><option>Italiano</option><option>Inglese</option><option>Altra lingua (da concordare)</option></select>''',
     '''<label class="l" for="x1">Language of the visit <span class="req">*</span></label><select id="x1"><option value="">Select</option><option value="Italiano">Italian</option><option value="Inglese">English</option><option value="Altra lingua (da concordare)">Other language (to be agreed)</option></select>'''),
    ('third:"Tipologia di visitatori"', 'third:"Type of visitors"'),
    ('scuole:{t:"Museo della Memoria · Scuole",sub:"Percorsi didattici per le scuole"', 'scuole:{t:"Museum of Memory · Schools",sub:"Educational programmes for schools"'),
    # --- attività scuole
    ('["Perché la Shoah? Significato e storia dello sterminio","Primarie, secondarie di primo e secondo grado","2 ore",6]', '["Why the Shoah? Meaning and history of the extermination","Primary, lower and upper secondary","2 hours",6]'),
    ('["Tuffo nella Memoria – visita guidata al museo","Primarie, secondarie di primo e secondo grado","2 ore",6]', '["Diving into Memory – guided visit to the museum","Primary, lower and upper secondary","2 hours",6]'),
    ('["Non perdere la memoria (visita guidata + attività laboratoriale)","Primarie, secondarie di primo e secondo grado","2 ore",6]', '["Don\'t lose the memory (guided visit + workshop)","Primary, lower and upper secondary","2 hours",6]'),
    ('["Gioco dell\'oca al museo (visita guidata + gioco)","Primarie, secondarie di primo e secondo grado","2 ore",7]', '["Snakes-and-ladders at the museum (guided visit + game)","Primary, lower and upper secondary","2 hours",7]'),
    ('["Caccia al tesoro al museo (visita guidata + gioco)","Primarie, secondarie di primo e secondo grado","2 ore",7]', '["Treasure hunt at the museum (guided visit + game)","Primary, lower and upper secondary","2 hours",7]'),
    ('["La valigia della speranza (visita guidata + attività laboratoriale)","Primarie e secondarie di primo grado","2 ore",8]', '["The suitcase of hope (guided visit + workshop)","Primary and lower secondary","2 hours",8]'),
    ('["Sulla via della salvezza (visita guidata)","Primarie, secondarie di primo e secondo grado","2 ore",8]', '["On the road to rescue (guided visit)","Primary, lower and upper secondary","2 hours",8]'),
    ('["I Giusti della Shoah e i Giusti di oggi: coltiviamo la memoria e tuteliamo i diritti","Secondarie di primo e secondo grado","2 ore",6]', '["The Righteous of the Shoah and the Righteous of today: cultivating memory and protecting rights","Lower and upper secondary","2 hours",6]'),
    ('["Successo, sport e sacrificio: l\'esempio di Gino Bartali","Secondarie di primo e secondo grado","2 ore",6]', '["Success, sport and sacrifice: the example of Gino Bartali","Lower and upper secondary","2 hours",6]'),
    ('["Spirito di Assisi, diversità e accoglienza ieri e oggi","Primarie (ultimi anni) e secondarie","1 ora e 30 minuti",6]', '["Spirit of Assisi, diversity and welcome yesterday and today","Primary (upper years) and secondary","1 hour 30 minutes",6]'),
    # --- pagina scuole
    ("document.title='Museo della Memoria · Scuole · Prenotazioni';", "document.title='Museum of Memory · Schools · Bookings';"),
    ('<a class="pill" href="#museo" style="align-self:flex-start">← Torna al Museo</a>', '<a class="pill" href="#museo" style="align-self:flex-start">← Back to the Museum</a>'),
    ('<b>Brochure dei percorsi</b><span><a href="${BROCHURE}" target="_blank" rel="noopener">Progetti per le scuole 2026/2027 (PDF)</a></span>', '<b>Programmes brochure</b><span><a href="${BROCHURE}" target="_blank" rel="noopener">Projects for schools 2026/2027 (PDF, in Italian)</a></span>'),
    ('<b>Disponibilità del Museo</b><span>Telefono: 075.812483</span>', '<b>Museum availability</b><span>Phone: +39 075.812483</span>'),
    ('<b>Indirizzo</b><span>Piazza del Vescovado, 3<br>06081 Assisi (PG) · Italia</span>', '<b>Address</b><span>Piazza del Vescovado, 3<br>06081 Assisi (PG) · Italy</span>'),
    ('<h2>Museo della Memoria · Scuole</h2><p>Percorsi didattici per le scuole di ogni ordine e grado · Anno 2026/2027</p>', '<h2>Museum of Memory · Schools</h2><p>Educational programmes for schools of every level · School year 2026/2027</p>'),
    ('<h4>Come prenotare</h4><ol style="margin:0 0 6px;padding-left:20px;line-height:1.6"><li>Telefona allo <b>075.812483</b> per verificare la disponibilità del Museo.</li><li>Compila la scheda di prenotazione qui sotto <b>almeno 20 giorni prima</b> della data dell\'attività.</li><li>Riceverai un\'email con il riepilogo della richiesta; il Museo ti contatterà per la conferma.</li></ol>',
     '<h4>How to book</h4><ol style="margin:0 0 6px;padding-left:20px;line-height:1.6"><li>Call <b>+39 075.812483</b> to check the Museum\'s availability.</li><li>Fill in the booking form below <b>at least 20 days before</b> the date of the activity.</li><li>You will receive an email summarising your request; the Museum will contact you to confirm.</li></ol>'),
    ('<p class="legend">Si possono scegliere più attività, da svolgere in un\'unica soluzione o in più soluzioni. Le attività laboratoriali sono facoltative e propedeutiche a una produzione finale. <a href="${BROCHURE}" target="_blank" rel="noopener">Scarica la brochure completa con la descrizione dei percorsi</a>.</p>',
     '<p class="legend">You can choose more than one activity, to be done in a single visit or in several. Workshops are optional and lead to a final piece of work. <a href="${BROCHURE}" target="_blank" rel="noopener">Download the full brochure describing the programmes (in Italian)</a>.</p>'),
    ('<h4>Percorsi didattici</h4><div class="tw"><table><thead><tr><th>Attività</th><th>Destinatari</th><th>Durata</th><th class="n">Costo</th></tr></thead>', '<h4>Educational programmes</h4><div class="tw"><table><thead><tr><th>Activity</th><th>For</th><th>Length</th><th class="n">Price</th></tr></thead>'),
    ('${eur(a[3])} a studente</td>', '${eur(a[3])} per student</td>'),
    ('<h4>Scheda di prenotazione</h4>', '<h4>Booking form</h4>'),
    ('<label class="l" for="sS">Scuola <span class="req">*</span>', '<label class="l" for="sS">School <span class="req">*</span>'),
    ('<label class="l" for="sL">Località <span class="req">*</span>', '<label class="l" for="sL">Town <span class="req">*</span>'),
    ('<label class="l" for="sC">Classe <span class="req">*</span></label><input type="text" id="sC" maxlength="60" placeholder="Es. 3ª B">', '<label class="l" for="sC">Class <span class="req">*</span></label><input type="text" id="sC" maxlength="60" placeholder="E.g. Year 8 B">'),
    ('<label class="l" for="sA">Numero alunni <span class="req">*</span>', '<label class="l" for="sA">Number of pupils <span class="req">*</span>'),
    ('<label class="l" for="sN">Numero accompagnatori <span class="req">*</span>', '<label class="l" for="sN">Number of accompanying adults <span class="req">*</span>'),
    ('<label class="l" for="sD">Docente di riferimento <span class="req">*</span></label><input type="text" id="sD" maxlength="120" placeholder="Nome e cognome"', '<label class="l" for="sD">Teacher in charge <span class="req">*</span></label><input type="text" id="sD" maxlength="120" placeholder="First name and surname"'),
    ('<label class="l" for="sT">Tel. cellulare <span class="req">*</span>', '<label class="l" for="sT">Mobile phone <span class="req">*</span>'),
    ('<label class="l" for="sG">Data dell\'attività didattica <span class="req">*</span>', '<label class="l" for="sG">Date of the activity <span class="req">*</span>'),
    ('<label class="l" for="sO">Orario <span class="req">*</span></label><select id="sO"><option value="">Scegli prima la data</option>', '<label class="l" for="sO">Time <span class="req">*</span></label><select id="sO"><option value="">Choose the date first</option>'),
    ('<span class="l">Attività didattiche interessate <span class="req">*</span></span>', '<span class="l">Activities you are interested in <span class="req">*</span></span>'),
    ('<label class="l" for="sX">Note</label>', '<label class="l" for="sX">Notes</label>'),
    ('<span>Abbiamo già verificato la disponibilità del Museo telefonando allo 075.812483. <span class="req">*</span></span>', '<span>We have already checked the Museum\'s availability by calling +39 075.812483. <span class="req">*</span></span>'),
    ('<span>Sono il docente di riferimento e invio questa scheda per conto della scuola, al posto di firma e timbro. <span class="req">*</span></span>', '<span>I am the teacher in charge and I am sending this form on behalf of the school, in place of signature and stamp. <span class="req">*</span></span>'),
    ('id="sGo">Invia la scheda di prenotazione</button>', 'id="sGo">Send the booking form</button>'),
    ("'<option value=\"\">Seleziona</option>'+SC_ORARI", "'<option value=\"\">Select</option>'+SC_ORARI"),
    (":'<option value=\"\">Scegli prima la data</option>'}", ":'<option value=\"\">Choose the date first</option>'}"),
    ("return E('Compila tutti i campi obbligatori contrassegnati da *.');", "return E('Please fill in all the required fields marked with *.');"),
    ("return E('Indica il numero degli alunni.');", "return E('Please enter the number of pupils.');"),
    ("return E('Indica il numero degli accompagnatori.');", "return E('Please enter the number of accompanying adults.');"),
    ("return E(\"Controlla l'indirizzo e-mail.\");", "return E('Please check the email address.');"),
    ("return E(\"Indica la data dell'attività.\");", "return E('Please enter the date of the activity.');"),
    ("return E('La scheda va inviata almeno 20 giorni prima della data dell\\'attività: scegli una data a partire da '+fmt(mn)+'.');", "return E('The form must be sent at least 20 days before the activity: please choose a date from '+fmt(mn)+'.');"),
    ("return E(\"Scegli l'orario.\");", "return E('Please choose the time.');"),
    ("return E('Scegli almeno un\\'attività didattica.');", "return E('Please choose at least one activity.');"),
    ("return E('Prima di inviare la scheda verifica la disponibilità telefonando allo 075.812483.');", "return E('Before sending the form please check availability by calling +39 075.812483.');"),
    ("return E('Per inviare la scheda devi spuntare le conferme obbligatorie.');", "return E('To send the form you must tick the required confirmations.');"),
    ("bt.textContent='Invio in corso…';\n  try{const r=API?await api('scuola'", "bt.textContent='Sending…';\n  try{const r=API?await api('scuola'"),
    ('<h3 style="font-size:28px">Richiesta inviata</h3><p>Codice della richiesta</p>', '<h3 style="font-size:28px">Request sent</h3><p>Request code</p>'),
    ('<p>Abbiamo inviato il riepilogo a <b>${esc(d.email)}</b>. Il Museo della Memoria ti contatterà per confermare la prenotazione.</p><p><a href="#museo">← Torna al Museo</a></p>', '<p>We have sent the summary to <b>${esc(d.email)}</b>. The Museum of Memory will contact you to confirm the booking.</p><p><a href="#museo">← Back to the Museum</a></p>'),
    ("bt.textContent='Invia la scheda di prenotazione';E(e.message||'Errore di connessione: riprova.')", "bt.textContent='Send the booking form';E(e.message||'Connection error: please try again.')"),
    # --- costanti
    ('const STEPS=["Partecipanti","Data e Ora","Informazioni personali","Pagamento","Privacy"];', 'const STEPS=["Participants","Date and time","Personal details","Payment","Privacy"];'),
    ('const MESI=["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];', 'const MESI=["January","February","March","April","May","June","July","August","September","October","November","December"];'),
    ("${m||'Caricamento…'}", "${m||'Loading…'}"),
    ("const SALA_TXT='Sala della Spogliazione occupata: massimo 60 persone';", "const SALA_TXT='Hall of the Renunciation in use: at most 60 people';"),
    # --- home
    ('document.title="Prenotazioni Santuario Spogliazione";', 'document.title="Bookings · Shrine of the Renunciation, Assisi";'),
    ('<h1>Prenota la tua visita al Santuario della Spogliazione</h1><p>Messe, catechesi e visite nel luogo dove Francesco si spogliò di tutto davanti al Vescovo di Assisi.</p>',
     '<h1>Book your visit to the Shrine of the Renunciation</h1><p>Masses, catechesis and visits in the place where Francis stripped himself of everything before the Bishop of Assisi.</p>'),
    ("<p>Benvenuti! Il Santuario è lieto di accogliere pellegrini e visitatori presso la chiesa di Santa Maria Maggiore, dove sono custodite le spoglie mortali di San Carlo Acutis, e il Vescovado, dove è l'Antica Porta attraversata da San Francesco più volte nella Sua vita. L'ingresso in chiesa per i singoli fedeli è libero. Per i gruppi (parrocchie, scuole, associazioni, agenzie) è necessaria la prenotazione, per garantire l'accoglienza ed evitare attese.</p><p>Scegli qui sotto il servizio che desideri prenotare. Per richieste particolari contatta la segreteria del Santuario allo 075.6971311.</p>",
     "<p>Welcome! The Shrine is glad to welcome pilgrims and visitors to the church of Santa Maria Maggiore, where the mortal remains of Saint Carlo Acutis are kept, and to the Bishop's Palace, home of the Old Gate that Saint Francis passed through many times in his life. Entry to the church is free for individual worshippers. Groups (parishes, schools, associations, agencies) must book, so that we can welcome them properly and avoid waiting.</p><p>Choose below the service you would like to book. For special requests please contact the Shrine office on +39 075.6971311.</p>"),
    ("${s.off?'Prossimamente':'Procedi <span aria-hidden=\"true\">→</span>'}", "${s.off?'Coming soon':'Continue <span aria-hidden=\"true\">→</span>'}"),
    ("'<p class=\"note\">Prototipo dimostrativo: disponibilità, orari e prezzi sono dati di esempio.</p>'", "'<p class=\"note\">Demo prototype: availability, times and prices are sample data.</p>'"),
    # --- servizio non attivo
    ("document.title=s.t+' · Prenotazioni';\n app.innerHTML=`<div class=\"wrap\" style=\"padding:40px 0 60px\"><h1>${s.t}</h1><p class=\"warn\" style=\"margin:20px 0\">${s.off} Per informazioni contatta la Segreteria allo 075.6971311.</p><a href=\"#home\">← Torna ai servizi</a></div>`",
     "document.title=s.t+' · Bookings';\n app.innerHTML=`<div class=\"wrap\" style=\"padding:40px 0 60px\"><h1>${s.t}</h1><p class=\"warn\" style=\"margin:20px 0\">${s.off} For information please contact the Office on +39 075.6971311.</p><a href=\"#home\">← Back to services</a></div>`"),
    # --- pagina servizio
    ('const s=S[k];document.title=s.t+" · Prenotazioni";', 'const s=S[k];document.title=s.t+" · Bookings";'),
    ('<a class="pill" href="#home" style="align-self:flex-start">← Torna indietro</a>', '<a class="pill" href="#home" style="align-self:flex-start">← Back</a>'),
    ('<details><summary>Informazioni</summary>', '<details><summary>Information</summary>'),
    ('<details><summary>Regolamento</summary>', '<details><summary>Rules</summary>'),
    ('<details><summary>Come arrivare</summary><div class="in"><p>Il Santuario si trova in ', '<details><summary>How to get here</summary><div class="in"><p>The Shrine is in '),
    ('(apri in Google Maps), a 5 minuti a piedi da Piazza del Comune.</p><p>Nelle vicinanze c\'è il parcheggio multipiano ', '(open in Google Maps), a 5-minute walk from Piazza del Comune.</p><p>Nearby is the multi-storey car park '),
    ('Parcheggio di Mojano</a>. In alternativa c\'è il parcheggio di Porta Nuova (navetta/scale mobili).</p>', 'Mojano car park</a>. Alternatively there is the Porta Nuova car park (shuttle/escalators).</p>'),
    ('<b>Contattaci</b><span>Telefono: 075.6971311</span>', '<b>Contact us</b><span>Phone: +39 075.6971311</span>'),
    # --- passi del modulo
    ("const nav=(next='Avanti')=>", "const nav=(next='Next')=>"),
    ("id=\"prev\" ${st.step===0?'disabled':''}>Indietro</button>", "id=\"prev\" ${st.step===0?'disabled':''}>Back</button>"),
    ("<h4>Partecipanti</h4><p>La prenotazione è <b>${st.svc==='messe'||st.svc==='catechesi'?'obbligatoria per gruppi composti da almeno 10 persone':'obbligatoria per i gruppi'}</b>${st.svc==='messe'||st.svc==='catechesi'?'':' e consigliata per i singoli'}.${st.svc==='messe'?' <b>Le Sante Messe sono prenotabili solo se il gruppo ha il proprio Celebrante.</b>':''}",
     "<h4>Participants</h4><p>Booking is <b>${st.svc==='messe'||st.svc==='catechesi'?'required for groups of at least 10 people':'required for groups'}</b>${st.svc==='messe'||st.svc==='catechesi'?'':' and recommended for individuals'}.${st.svc==='messe'?' <b>Holy Masses can only be booked if the group has its own celebrant.</b>':''}"),
    ('<div class="warn"><b>Attenzione!</b>${s.warn}</div>', '<div class="warn"><b>Please note</b>${s.warn}</div>'),
    ('<h4>Biglietti</h4>', '<h4>Tickets</h4>'),
    ('<label class="l" for="tI">Intero (', '<label class="l" for="tI">Full price ('),
    ('<label class="l" for="tR">Ridotto (', '<label class="l" for="tR">Reduced ('),
    ('<label class="l" for="nP">Seleziona numero di persone</label><select id="nP" style="max-width:220px"><option value="">Seleziona</option>', '<label class="l" for="nP">Select the number of people</label><select id="nP" style="max-width:220px"><option value="">Select</option>'),
    ("${eur(s.price)} a persona${st.n?` · Totale: ${eur(st.n*s.price)}`:''}", "${eur(s.price)} per person${st.n?` · Total: ${eur(st.n*s.price)}`:''}"),
    ("<p class=\"legend\">La visita va prenotata almeno ${s.anticipo} giorni prima.</p>", "<p class=\"legend\">The visit must be booked at least ${s.anticipo} days in advance.</p>"),
    ('<b>Sei una scuola?</b>Per le classi ci sono percorsi didattici dedicati, con un modulo di prenotazione apposito: <a href="#scuole">vai alla pagina Scuole</a>.', '<b>Are you a school?</b>There are dedicated educational programmes for classes, with their own booking form: <a href="#scuole">go to the Schools page</a>.'),
    ("`Totale: ${st.n} persone · ${eur(total())}`", "`Total: ${st.n} people · ${eur(total())}`"),
    ("textContent=`${eur(s.price)} a persona`+(st.n?` · Totale: ${eur(st.n*s.price)}`:'')", "textContent=`${eur(s.price)} per person`+(st.n?` · Total: ${eur(st.n*s.price)}`:'')"),
    ("<h4>Calendario</h4><p style=\"margin:0\">Seleziona la data, poi scegli l'orario.</p>", "<h4>Calendar</h4><p style=\"margin:0\">Select the date, then choose the time.</p>"),
    ("<button id=\"pm\" ${m<=minM?'disabled':''}>‹ Precedente</button>", "<button id=\"pm\" ${m<=minM?'disabled':''}>‹ Previous</button>"),
    ("<button id=\"nm\" ${m>=maxM?'disabled':''}>Successivo ›</button>", "<button id=\"nm\" ${m>=maxM?'disabled':''}>Next ›</button>"),
    ('${["Lun","Mar","Mer","Gio","Ven","Sab","Dom"].map(', '${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].map('),
    ("<p class=\"legend\">Le date cerchiate hanno posti disponibili per ${st.n} ${st.n==1?'persona':'persone'}.</p>", "<p class=\"legend\">Circled dates have places available for ${st.n} ${st.n==1?'person':'people'}.</p>"),
    ("<div class=\"chosen\">${fmt(st.date)} · ore ${st.time}</div>", "<div class=\"chosen\">${fmt(st.date)} · ${st.time}</div>"),
    ('<h4>Informazioni personali <small style="font-weight:400">(indicare quelle del Capogruppo)</small></h4>', '<h4>Personal details <small style="font-weight:400">(of the group leader)</small></h4>'),
    ('<label class="l" for="nome">Nome <span class="req">*</span>', '<label class="l" for="nome">First name <span class="req">*</span>'),
    ('<label class="l" for="cognome">Cognome <span class="req">*</span>', '<label class="l" for="cognome">Surname <span class="req">*</span>'),
    ('<label class="l" for="gruppo">Nome gruppo</label>', '<label class="l" for="gruppo">Group name</label>'),
    ('<label class="l" for="cell">Cellulare <span class="req">*</span>', '<label class="l" for="cell">Mobile phone <span class="req">*</span>'),
    ('<label class="l" for="citta">Città</label>', '<label class="l" for="citta">Town/city</label>'),
    ('<label class="l" for="prov">Provincia <span class="req">*</span>', '<label class="l" for="prov">Province/state <span class="req">*</span>'),
    ('<label class="l" for="cap">CAP <span class="req">*</span>', '<label class="l" for="cap">Postcode <span class="req">*</span>'),
    ("<label class=\"l\" for=\"naz\">Nazione <span class=\"req\">*</span></label><input type=\"text\" id=\"naz\" maxlength=\"60\" autocomplete=\"country-name\" value=\"${esc(d.naz??'Italia')}\">", "<label class=\"l\" for=\"naz\">Country <span class=\"req\">*</span></label><input type=\"text\" id=\"naz\" maxlength=\"60\" autocomplete=\"country-name\" value=\"${esc(d.naz??'')}\">"),
    ("<span>La prenotazione è fatta da un'agenzia</span>", "<span>The booking is made by a travel agency</span>"),
    ('<label class="l" for="agN">Nome agenzia <span class="req">*</span>', '<label class="l" for="agN">Agency name <span class="req">*</span>'),
    ('<label class="l" for="agR">Referente agenzia <span class="req">*</span>', '<label class="l" for="agR">Agency contact person <span class="req">*</span>'),
    ('<label class="l" for="agT">Telefono agenzia <span class="req">*</span>', '<label class="l" for="agT">Agency phone <span class="req">*</span>'),
    ('<label class="l" for="agE">Email agenzia <span class="req">*</span>', '<label class="l" for="agE">Agency email <span class="req">*</span>'),
    ('<label class="l" for="dis">Numero disabili</label>', '<label class="l" for="dis">People with disabilities (number)</label>'),
    ('<label class="l" for="note">Note per il Santuario</label>', '<label class="l" for="note">Notes for the Shrine</label>'),
    ("o.textContent='Formato non valido: carica un PDF, JPG o PNG.'", "o.textContent='Invalid format: please upload a PDF, JPG or PNG.'"),
    ("o.textContent='File troppo grande: massimo 1,5 MB.'", "o.textContent='File too large: maximum 1.5 MB.'"),
    ("o.textContent='Caricato: '+f.name", "o.textContent='Uploaded: '+f.name"),
    # telefono internazionale (la versione italiana ha il prefisso +39 fisso)
    ('<div class="tel"><span>IT +39</span><input type="tel" id="cell" autocomplete="tel-national"', '<div class="tel"><input type="tel" id="cell" autocomplete="tel" placeholder="+44 7700 900123"'),
    ("if(!/^[0-9 ]{8,13}$/.test(d.cell))", "if(!/^\\+?[0-9 ().-]{6,22}$/.test(d.cell))"),
    ("`${d.email||''} · +39 ${d.cell||''}`", "`${d.email||''} · ${d.cell||''}`"),
    ("${['Don','Padre','Fra','Mons.','Sac.'].map(o=>`<option ${c.titolo===o?'selected':''}>${o}</option>`).join('')}",
     "${[['Don','Rev. (Don)'],['Padre','Father (Fr.)'],['Fra','Brother (Br.)'],['Mons.','Monsignor (Mgr.)'],['Sac.','Rev.']].map(([o,l])=>`<option value=\"${o}\" ${c.titolo===o?'selected':''}>${l}</option>`).join('')}"),
    # celebrante
    ('<h5>Dati del Celebrante del gruppo</h5>', "<h5>Details of the group's celebrant</h5>"),
    ('<label class="l" for="cT">Titolo</label>', '<label class="l" for="cT">Title</label>'),
    ('<label class="l" for="cN">Nome <span class="req">*</span>', '<label class="l" for="cN">First name <span class="req">*</span>'),
    ('<label class="l" for="cC">Cognome <span class="req">*</span>', '<label class="l" for="cC">Surname <span class="req">*</span>'),
    ('<label class="l" for="cD">Diocesi o Ordine religioso <span class="req">*</span></label><input type="text" id="cD" placeholder="Es. Diocesi di Bergamo, OFM Conv."', '<label class="l" for="cD">Diocese or religious order <span class="req">*</span></label><input type="text" id="cD" placeholder="E.g. Archdiocese of Westminster, OFM Conv."'),
    ('<label class="l" for="cE">Email del celebrante <span class="req">*</span>', "<label class=\"l\" for=\"cE\">Celebrant's email <span class=\"req\">*</span>"),
    ('<label class="l" for="cP">Telefono del celebrante</label>', "<label class=\"l\" for=\"cP\">Celebrant's phone</label>"),
    ('<label class="l" for="cX">Scadenza del celebret</label>', '<label class="l" for="cX">Celebret expiry date</label>'),
    ('<label class="l" for="cM">Email della Curia o dell\'Ordinario che lo ha rilasciato</label><input type="email" id="cM" placeholder="cancelleria@diocesi.it"', '<label class="l" for="cM">Email of the Curia or Ordinary who issued it</label><input type="email" id="cM" placeholder="chancery@diocese.org"'),
    ('<label class="l" for="cF">Celebret in corso di validità (facoltativo)</label>', '<label class="l" for="cF">Valid celebret (optional)</label>'),
    ("${st.celebret?'Caricato: '+esc(st.celebret.name):''}", "${st.celebret?'Uploaded: '+esc(st.celebret.name):''}"),
    ('PDF, JPG o PNG, massimo 1,5 MB. Senza celebret valido il sacerdote non potrà presiedere.', 'PDF, JPG or PNG, maximum 1.5 MB. Without a valid celebret the priest will not be able to preside.'),
    # pagamento
    ("<h4>Modalità di pagamento</h4><div class=\"price\"><b>${t?'Prezzo':'Contributo'}:</b> ${t?eur(t):'offerta libera'}</div>", "<h4>Payment</h4><div class=\"price\"><b>${t?'Price':'Contribution'}:</b> ${t?eur(t):'free-will offering'}</div>"),
    (">Pagamento anticipato (carta di credito)</label>", ">Advance payment (credit card)</label>"),
    (">Pagamento in loco presso la segreteria</label>", ">Payment on site at the office</label>"),
    (">Offerta libera in loco</label>", ">Free-will offering on site</label>"),
    (">Offerta online (carta di credito)</label>", ">Online offering (credit card)</label>"),
    ("'<p class=\"legend\">Il pagamento online verrà collegato al circuito del Santuario nella versione definitiva.</p>'", "'<p class=\"legend\">Online payment will be connected in the final version.</p>'"),
    # riepilogo e privacy
    ('<h4>Riepilogo</h4>', '<h4>Summary</h4>'),
    ("<span>Ho letto l'informativa sul trattamento dei dati personali (Reg. UE 2016/679) e acconsento al trattamento per la gestione della prenotazione. <span class=\"req\">*</span></span></label>\n  <label class=\"chk\"><input type=\"checkbox\" id=\"p2\"",
     "<span>I have read the privacy notice (EU Regulation 2016/679) and I consent to the processing of my data to manage the booking. <span class=\"req\">*</span></span></label>\n  <label class=\"chk\"><input type=\"checkbox\" id=\"p2\""),
    ('<span>Accetto il regolamento del Santuario per questo servizio. <span class="req">*</span></span>', "<span>I accept the Shrine's rules for this service. <span class=\"req\">*</span></span>"),
    ('<span>Desidero ricevere notizie sulle iniziative del Santuario (facoltativo).</span>', "<span>I would like to receive news about the Shrine's activities (optional).</span>"),
    ("${nav('Conferma prenotazione')}", "${nav('Confirm booking')}"),
    # conferma
    ('<h3 style="font-size:28px">Prenotazione confermata</h3><p>Codice di prenotazione</p>', '<h3 style="font-size:28px">Booking confirmed</h3><p>Booking code</p>'),
    ("<p>Riceverai una conferma a <b>${esc(st.data.email)}</b>. Presenta il codice all'ingresso.</p>", '<p>You will receive a confirmation at <b>${esc(st.data.email)}</b>. Please show the code at the entrance.</p>'),
    ('<h4 style="margin-top:22px;text-align:left">Email di conferma inviata automaticamente al referente</h4>', '<h4 style="margin-top:22px;text-align:left">Confirmation email sent automatically to the group leader</h4>'),
    ("${API?'Ti abbiamo inviato questa email di conferma: se non la trovi, controlla anche la cartella spam.':'Simulazione: l\\'email non è stata spedita davvero. La prenotazione è già confermata e compare nell\\'Area amministratore.'}",
     "${API?'We have sent you this confirmation email: if you cannot find it, please check your spam folder too.':'Simulation: the email was not really sent.'}"),
    ('<a class="pill" href="#home">Torna ai servizi</a><a class="pill ghost" href="#admin">Apri l\'Area amministratore</a>', '<a class="pill" href="#home">Back to services</a>'),
    # riepilogo
    ('const r=[["Servizio",s.t],["Data",b.date?fmt(pd(b.date)):\'\'],["Orario",b.time||\'\'],["Persone",String(b.n)],["Referente",`${d.nome||\'\'} ${d.cognome||\'\'}`],["Gruppo",d.gruppo||\'—\']',
     'const r=[["Service",s.t],["Date",b.date?fmt(pd(b.date)):\'\'],["Time",b.time||\'\'],["People",String(b.n)],["Group leader",`${d.nome||\'\'} ${d.cognome||\'\'}`],["Group",d.gruppo||\'—\']'),
    ("r.push([b.svc==='messe'?'Celebrante':b.svc==='museo'?'Lingua':'Tema',", "r.push([b.svc==='messe'?'Celebrant':b.svc==='museo'?'Language':'Theme',"),
    ('r.push(["Provenienza",', 'r.push(["From",'),
    ('r.push(["Agenzia",', 'r.push(["Agency",'),
    ('r.push(["Contatti",', 'r.push(["Contacts",'),
    ('],["Pagamento",`${TL(b.pay)}', '],["Payment",`${TL(b.pay)}'),
    # errori del modulo
    ("err(s.price?'Indica almeno un biglietto.':'Seleziona il numero di persone.')", "err(s.price&&!s.unico?'Please enter at least one ticket.':'Please select the number of people.')"),
    ("err(`Massimo ${s.max} persone per turno: prenota più turni.`)", "err(`At most ${s.max} people per slot: please book more than one slot.`)"),
    ("err('Seleziona una data e un orario.')", "err('Please select a date and a time.')"),
    ("err('Compila i campi obbligatori contrassegnati da *.')", "err('Please fill in the required fields marked with *.')"),
    ("err('Scegli la lingua della visita.')", "err('Please choose the language of the visit.')"),
    ("err('Scegli il tema dell\\'incontro.')", "err('Please choose the theme of the meeting.')"),
    ("err('Compila tutti i dati dell\\'agenzia.')", "err('Please fill in all the agency details.')"),
    ("err('Inserisci un indirizzo email dell\\'agenzia valido.')", "err('Please enter a valid agency email address.')"),
    ("err('Inserisci un indirizzo email valido.')", "err('Please enter a valid email address.')"),
    ("err('Inserisci un numero di cellulare valido.')", "err('Please enter a valid mobile number.')"),
    ("err('Compila i dati del celebrante contrassegnati da *.')", "err(\"Please fill in the celebrant's details marked with *.\")"),
    ("err('Inserisci un indirizzo email valido per la Curia.')", "err('Please enter a valid email address for the Curia.')"),
    ("err('Il celebret risulta scaduto alla data della celebrazione: allegane uno in corso di validità.')", "err('The celebret will have expired by the date of the celebration: please attach a valid one.')"),
    ("err('Scegli una modalità di pagamento.')", "err('Please choose a payment method.')"),
    ("err('Per confermare devi accettare informativa privacy e regolamento.')", "err('To confirm you must accept the privacy notice and the rules.')"),
    ("bt.textContent='Invio in corso…';\n const dk=key(st.date)", "bt.textContent='Sending…';\n const dk=key(st.date)"),
    ("err(e.message||'Errore di connessione: riprova.');if(e.full)", "err(e.message||'Connection error: please try again.');if(e.full)"),
    # finestra orari
    ("'Seleziona orario · '+d.toLocaleDateString(LOC)", "'Choose a time · '+d.toLocaleDateString(LOC)"),
    ("<small>${p?`(${p} posti)`:'completo'}</small>", "<small>${p?`(${p} places)`:'full'}</small>"),
    ("<b>Attenzione</b>In alcuni orari la Sala della Spogliazione è occupata: possono essere accolti al massimo ${S[st.svc].sala} partecipanti${st.n>S[st.svc].sala?', quindi per il tuo gruppo quegli orari non sono disponibili':''}.",
     "<b>Please note</b>At some times the Hall of the Renunciation is in use: at most ${S[st.svc].sala} participants can be welcomed${st.n>S[st.svc].sala?', so those times are not available for your group':''}."),
    # email di anteprima
    ('const MT={modificata:"Numero dei partecipanti aggiornato",curia:"Richiesta di verifica del celebret alla Curia",ricevuta:"Abbiamo ricevuto la tua richiesta di prenotazione",confermata:"La tua prenotazione è confermata",annullata:"La tua prenotazione è stata annullata"};',
     'const MT={modificata:"Number of participants updated",curia:"Request to the Curia to verify a celebret",ricevuta:"We have received your booking request",confermata:"Your booking is confirmed",annullata:"Your booking has been cancelled"};'),
    ("confermata:`${s.mailTesto?`<p>siamo lieti di confermare la tua prenotazione.</p>", "confermata:`${s.mailTesto?`<p>we are pleased to confirm your booking.</p>"),
    (":`<p>siamo lieti di confermare la tua prenotazione. Presenta questo codice all'ingresso.</p>`}", ":`<p>we are pleased to confirm your booking. Please show this code at the entrance.</p>`}"),
    ("<p><b>Indicazioni per la celebrazione</b></p>", "<p><b>Guidelines for the celebration</b></p>"),
    ("'<p>Ti chiediamo di arrivare 10 minuti prima dell\\'orario indicato.</p>'}", "'<p>Please arrive 10 minutes before the time shown.</p>'}"),
    ("<p>Abbiamo ricevuto il celebret di ${esc((b.data.cel.titolo||'')+' '+b.data.cel.nome+' '+b.data.cel.cognome)}: verrà verificato dalla sacrestia prima della celebrazione.</p>", "<p>We have received the celebret of ${esc((b.data.cel.titolo||'')+' '+b.data.cel.nome+' '+b.data.cel.cognome)}: it will be checked by the sacristy before the celebration.</p>"),
    ('<p>Se cambia il numero dei partecipanti puoi aggiornarlo tu, entro il giorno precedente la celebrazione: <a href="#modifica/${esc(b.id)}/${esc(b.tok)}">Modifica il numero dei partecipanti</a></p>', '<p>If the number of participants changes you can update it yourself, until the day before the celebration: <a href="#modifica/${esc(b.id)}/${esc(b.tok)}">Change the number of participants</a></p>'),
    ('modificata:`<p>ti confermiamo che il numero dei partecipanti della tua prenotazione è stato aggiornato a <b>${esc(b.n)}</b>.</p>', 'modificata:`<p>we confirm that the number of participants in your booking has been updated to <b>${esc(b.n)}</b>.</p>'),
    ('annullata:`<p>ti informiamo che la prenotazione indicata qui sotto è stata annullata. Per una nuova data puoi prenotare di nuovo online o contattare la Segreteria.</p>`', 'annullata:`<p>we inform you that the booking below has been cancelled. For a new date you can book again online or contact the Office.</p>`'),
    ('<dl class="mh"><dt>Da</dt><dd>Santuario della Spogliazione &lt;reliquiecarloacutis@gmail.com&gt;</dd><dt>A</dt><dd>${esc(m.to)}</dd><dt>Oggetto</dt><dd><b>${esc(m.subj)}</b></dd><dt>Inviata</dt>', '<dl class="mh"><dt>From</dt><dd>Santuario della Spogliazione &lt;reliquiecarloacutis@gmail.com&gt;</dd><dt>To</dt><dd>${esc(m.to)}</dd><dt>Subject</dt><dd><b>${esc(m.subj)}</b></dd><dt>Sent</dt>'),
    ('<div class="bar">Santuario della Spogliazione · Assisi</div><div class="c"><p>Gentile ${esc(d.nome)}', '<div class="bar">Shrine of the Renunciation · Assisi</div><div class="c"><p>Dear ${esc(d.nome)}'),
    ("<p>Codice: <span class=\"code2\">${esc(b.id)}</span></p><dl class=\"sum\">${summaryOf(b).filter(r=>r[0]!=='Contatti')", "<p>Code: <span class=\"code2\">${esc(b.id)}</span></p><dl class=\"sum\">${summaryOf(b).filter(r=>r[0]!=='Contacts')"),
    ('<p>Ti aspettiamo in Piazza del Vescovado, 3 · Assisi. Per modifiche rispondi a questa email o chiama il 075.6971311.</p><p>Pace e bene,<br>la Segreteria del Santuario</p>', '<p>We look forward to welcoming you at Piazza del Vescovado, 3 · Assisi. For changes reply to this email or call +39 075.6971311.</p><p>Peace and all good,<br>the Shrine Office</p>'),
    # modifica partecipanti
    ("document.title='Modifica partecipanti · Prenotazioni';", "document.title='Change participants · Bookings';"),
    ('<h1>Modifica prenotazione</h1><p class="warn">${esc(e.message)}</p><a href="#home">← Torna ai servizi</a>', '<h1>Change booking</h1><p class="warn">${esc(e.message)}</p><a href="#home">← Back to services</a>'),
    ('<h1>Modifica numero dei partecipanti</h1>', '<h1>Change the number of participants</h1>'),
    ('<dl class="sum"><dt>Codice</dt><dd>${esc(b.id)}</dd><dt>Servizio</dt><dd>${esc(s.t)}</dd><dt>Data</dt><dd>${fmt(pd(b.date))}</dd><dt>Orario</dt><dd>${esc(b.time)}</dd><dt>Referente</dt>', '<dl class="sum"><dt>Code</dt><dd>${esc(b.id)}</dd><dt>Service</dt><dd>${esc(s.t)}</dd><dt>Date</dt><dd>${fmt(pd(b.date))}</dd><dt>Time</dt><dd>${esc(b.time)}</dd><dt>Group leader</dt>'),
    ("${b.gruppo?`<dt>Gruppo</dt><dd>${esc(b.gruppo)}</dd>`:''}<dt>Partecipanti attuali</dt>", "${b.gruppo?`<dt>Group</dt><dd>${esc(b.gruppo)}</dd>`:''}<dt>Current participants</dt>"),
    ('style="margin-top:16px">Nuovo numero di partecipanti (da ${e.min} a ${e.max})</label>', 'style="margin-top:16px">New number of participants (from ${e.min} to ${e.max})</label>'),
    ('id="saveN" style="margin-top:12px">Salva la modifica</button>', 'id="saveN" style="margin-top:12px">Save the change</button>'),
    ('<p style="margin-top:16px"><a href="#home">← Torna ai servizi</a></p>', '<p style="margin-top:16px"><a href="#home">← Back to services</a></p>'),
    ("bt.textContent='Salvataggio…';", "bt.textContent='Saving…';"),
    ("bt.textContent='Salvato';", "bt.textContent='Saved';"),
    ("er.textContent=x.invariato?'Il numero era già questo: nessuna modifica.':'Fatto! Ti abbiamo inviato un\\'email di conferma con il nuovo numero.';setTimeout(()=>{bt.disabled=false;bt.textContent='Salva la modifica'},1500)",
     "er.textContent=x.invariato?'The number was already this: nothing changed.':'Done! We have sent you a confirmation email with the new number.';setTimeout(()=>{bt.disabled=false;bt.textContent='Save the change'},1500)"),
    ("catch(e2){bt.disabled=false;bt.textContent='Salva la modifica';", "catch(e2){bt.disabled=false;bt.textContent='Save the change';"),
    ("'<div class=\"wrap\"><p class=\"warn\" style=\"margin:40px 0\">Modifica disponibile solo con il servizio online.</p></div>'", "'<div class=\"wrap\"><p class=\"warn\" style=\"margin:40px 0\">Changes are only available with the online service.</p></div>'"),
    ('<p class="warn" style="margin:40px 0">Il servizio di prenotazione non è raggiungibile in questo momento. Riprova tra qualche minuto.</p>', '<p class="warn" style="margin:40px 0">The booking service cannot be reached at the moment. Please try again in a few minutes.</p>'),
]


def main():
    s = open(SRC, encoding='utf-8').read()
    missing = []
    for it, en in PAIRS:
        if it not in s:
            missing.append(it)
            continue
        s = s.replace(it, en)
    if missing:
        print('Testi non trovati in index.html (aggiorna la traduzione):', file=sys.stderr)
        for m in missing:
            print(' -', m[:140], file=sys.stderr)
        sys.exit(1)
    open(DST, 'w', encoding='utf-8').write(s)
    print('Creato', DST)


if __name__ == '__main__':
    main()
