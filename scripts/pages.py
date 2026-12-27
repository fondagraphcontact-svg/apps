"""Pages publiques (aide et confidentialité) des deux apps."""
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = 'fondagraph.contact@gmail.com'
E, F = 'Electro Meca View', 'FondaGraph'


def page(chemin, titre, app, fond, accent, corps, lang='fr'):
    p = os.path.join(R, chemin)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(f'''<!doctype html><html lang="{lang}"{' dir="rtl"' if lang == "ar" else ""}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titre}, {app}</title><style>
*{{box-sizing:border-box}}body{{margin:0;font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;color:#18202e;background:#f5f7fa}}header{{background:{fond};color:#fff;padding:44px 20px 36px}}header div,main{{max-width:680px;margin:auto}}header p{{margin:0;font-weight:600;color:{accent}}}h1{{margin:4px 0 0;font-size:32px;line-height:1.2;text-wrap:balance}}main{{padding:12px 20px 60px}}h2{{font-size:20px;margin:32px 0 4px}}p{{margin:8px 0}}a{{color:#1f4fd8}}nav{{margin-top:44px;padding-top:16px;border-top:1px solid #d5dbe6}}</style></head><body><header><div><p>{app}</p><h1>{titre}</h1></div></header><main>{corps}</main></body></html>''')


def q(*l):
    return ''.join(f'<h2>{a}</h2><p>{b}</p>' for a, b in l)


c = f'<a href="mailto:{M}">{M}</a>'
emv, fg = ('#0b2e5c', '#ffb45c'), ('#10131a', '#f0b94d')

page('emv/index.html', 'Aide', E, *emv, f'<p>Une question, un bug, un contenu à corriger ? Écris à {c}. Précise ton modèle d’iPhone et le véhicule concerné.</p>' + q(
    ('Comment choisir mon véhicule ?', 'Dans l’onglet Véhicule, cherche la marque et le modèle. Tu peux aussi saisir le VIN (carte grise, case E) : l’app reconnaît le constructeur, puis tu choisis le modèle.'),
    ('Que veulent dire les niveaux de gravité ?', 'Ils donnent un ordre d’idée. Un voyant rouge ou un doute sur les freins, la direction ou la surchauffe : arrête-toi et fais contrôler le véhicule.'),
    ('Comment trouver la référence d’une pièce ?', 'Ouvre la fiche de la pièce. Enregistre ton VIN, puis touche « Copier pour le magasin » : le vendeur a tout pour trouver la bonne référence. Tu peux aussi noter celle lue sur ta pièce ou ta facture. L’app ne propose pas de référence elle-même, car un même modèle peut en avoir plusieurs.'),
    ('L’app remplace-t-elle un garagiste ?', 'Non. Les contenus sont génériques et pédagogiques. Pour les valeurs exactes, suis la documentation du constructeur ou demande à un professionnel.'),
    ('Où sont mes données ?', 'Sur ton appareil uniquement. Si tu supprimes l’app, elles sont effacées.')) + '<nav><a href="confidentialite.html">Politique de confidentialité</a></nav>')

page('emv/confidentialite.html', 'Confidentialité', E, *emv, '<p>Dernière mise à jour : 26 décembre 2026.</p><p>Electro Meca View est éditée par Mohamed Angar, entrepreneur individuel, France. L’app fonctionne hors ligne, sans compte, sans publicité et sans mesure d’audience. Nous ne recevons aucune donnée depuis l’app.</p>' + q(
    ('Ce qui reste sur ton appareil', 'Véhicules choisis, carnet d’entretien, codes défaut relevés, dépenses, cases du pré-contrôle technique, favoris, références de pièces, VIN enregistrés, rappels et réglages. Ces données peuvent figurer dans la sauvegarde de ton iPhone si tu l’as activée. Supprimer l’app les efface de l’appareil.'),
    ('VIN', 'Le numéro est décodé sur l’appareil avec une table publique. Si tu l’enregistres, il reste sur l’appareil. L’app ne l’envoie jamais ; tu peux le copier toi-même pour un vendeur. L’app ne demande pas la plaque d’immatriculation.'),
    ('Recherche sur Internet', 'Le bouton « Chercher sur Internet » ouvre une recherche Google dans ton navigateur, avec le nom de la pièce et le modèle du véhicule. Le VIN n’y figure pas.'),
    ('Rapport PDF, export et e-mail', 'Ils sont créés sur l’appareil. C’est toi qui choisis de les envoyer, avec tes propres applications.'),
    ('Notifications', 'Les rappels d’entretien sont programmés sur l’appareil, seulement si tu l’autorises. Aucun serveur n’est utilisé.'),
    ('Si tu nous écris', 'Nous utilisons ton adresse e-mail et ton message uniquement pour te répondre. Tu peux demander leur suppression à tout moment.'),
    ('Contact', c)) + '<nav><a href="./">Aide</a></nav>')

page('fondagraph/index.html', 'Aide', F, *fg, f'<p>Une question, un bug, une erreur dans une annonce ? Écris à {c}.</p>' + q(
    ('D’où viennent les annonces ?', 'De publications officielles : BCE, Réserve fédérale, Banque d’Angleterre, Eurostat, BEA, BLS, Census et EIA. Chaque annonce renvoie vers sa source. La liste est actualisée plusieurs fois par jour.'),
    ('Que mesure l’impact ?', 'L’ampleur possible de la réaction des marchés, selon des règles affichées dans l’app. Il n’indique jamais un sens, à la hausse ou à la baisse.'),
    ('À quelle heure sont les annonces ?', 'Les heures sont converties à l’heure de ton téléphone. Tu peux activer une notification une heure avant les annonces à impact fort, dans Agenda ou Profil.'),
    ('FondaGraph donne-t-il des conseils ?', 'Non. L’app informe et explique. Elle ne recommande aucun achat ni aucune vente et n’exécute aucun ordre. Investir comporte un risque de perte en capital.'),
    ('Les graphiques ne s’affichent pas', 'Ils sont fournis par TradingView et demandent une connexion. Vérifie dans Profil que « Graphique TradingView » est activé.')) + '<nav><a href="confidentialite.html">Politique de confidentialité</a> · <a href="privacy.html">Privacy policy (English)</a></nav>')

page('fondagraph/confidentialite.html', 'Confidentialité', F, *fg, '<p>Dernière mise à jour : 26 décembre 2026.</p><p>FondaGraph est édité par Mohamed Angar, entrepreneur individuel, France. L’app fonctionne sans compte, sans publicité et sans mesure d’audience.</p>' + q(
    ('Ce qui reste sur ton appareil', 'Ton niveau, tes marchés, les actifs suivis, les positions saisies et tes réglages. Nous ne les recevons pas. « Effacer mes données », dans Profil, les supprime.'),
    ('Actualisation des annonces', 'Pour afficher les annonces du jour, l’app télécharge des fichiers publics hébergés par GitHub, Inc. (GitHub Pages). Comme pour toute page web, GitHub reçoit ton adresse IP et la garde dans ses journaux techniques, pour la sécurité du service. Aucune information sur toi ou sur tes choix n’est envoyée. Voir la <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement">politique de GitHub</a>.'),
    ('Graphiques TradingView', 'Ils ne se chargent que si tu l’acceptes. TradingView reçoit alors ton adresse IP et des données techniques, et peut déposer des cookies. Tu peux changer d’avis dans Profil. Voir la <a href="https://www.tradingview.com/privacy-policy/">politique de TradingView</a>.'),
    ('Notifications', 'Les rappels sont programmés sur l’appareil, seulement si tu l’autorises. Aucun serveur n’est utilisé.'),
    ('Calendrier', 'Si tu ajoutes un événement à ton calendrier, l’écran d’ajout de ton iPhone s’ouvre et tu valides toi-même. Nous n’avons pas accès à tes événements.'),
    ('Si tu nous écris', 'Nous utilisons ton adresse e-mail et ton message uniquement pour te répondre. Tu peux demander leur suppression à tout moment.'),
    ('Tes droits', 'Tu peux nous écrire pour exercer tes droits ou, en cas de désaccord, saisir la CNIL (cnil.fr).'),
    ('Contact', c)) + '<nav><a href="./">Aide</a> · <a href="privacy.html">English</a></nav>')

page('fondagraph/privacy.html', 'Privacy', F, *fg, '<p>Last updated: 26 December 2026.</p><p>FondaGraph is published by Mohamed Angar, sole trader, France. The app works without an account, advertising or audience measurement.</p>' + q(
    ('What stays on your device', 'Your level, markets, followed assets, the positions you enter and your settings. We do not receive them. “Erase my data”, in Profile, deletes them.'),
    ('Refreshing announcements', 'To show the latest announcements, the app downloads public files hosted by GitHub, Inc. (GitHub Pages). As with any web page, GitHub receives your IP address and keeps it in technical logs for security. Nothing about you or your choices is sent. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub’s privacy statement</a>.'),
    ('TradingView charts', 'They load only if you agree. TradingView then receives your IP address and technical data and may set cookies. You can change your mind in Profile. See <a href="https://www.tradingview.com/privacy-policy/">TradingView’s policy</a>.'),
    ('Notifications', 'Reminders are scheduled on your device, only if you allow them. No server is involved.'),
    ('Calendar', 'If you add an event to your calendar, your iPhone’s own screen opens and you confirm it yourself. We have no access to your events.'),
    ('If you write to us', 'We use your email address and message only to reply. You can ask us to delete them at any time.'),
    ('Contact', c)) + '<nav><a href="./">Aide</a> · <a href="confidentialite.html">Français</a></nav>', 'en')

# Wa'y : même texte que dans l'appli (recitation-app, lib/strings.dart).
way = ('#0a2a1e', '#5be0ae')
edit = {'confidentialite': 'Français', 'privacy': 'English', 'khususiya': 'العربية'}


def wnav(ici):
    return '<nav>' + ' · '.join(f'<a href="{k}.html">{v}</a>' for k, v in edit.items() if k != ici) + '</nav>'


page('way/confidentialite.html', 'Confidentialité', 'Wa’y', *way, '<p>Dernière mise à jour : 27 décembre 2026.</p><p>Wa’y est éditée par Mohamed Angar, entrepreneur individuel, France.</p>' + q(
    ('Pas de compte, pas de pub', 'Wa’y ne te demande ni nom ni adresse, et ne suit personne. Tes progrès, favoris et réglages restent sur ton iPhone.'),
    ('Ta voix', 'Elle sert seulement à suivre ta récitation. La reconnaissance est faite par Apple, qui peut recevoir le son par Internet. Avec « Sans Internet » dans les réglages, elle reste sur l’iPhone. Wa’y n’enregistre rien.'),
    ('Ta position', 'Elle sert à calculer les horaires de prière et la qibla, sur l’iPhone. Elle n’est envoyée à personne. Si tu cherches les mosquées autour de toi, elle est transmise à Plans, d’Apple.'),
    ('Les récitations', 'Elles viennent d’Internet. Le site qui les héberge voit l’adresse de ta connexion, comme pour n’importe quel site.'),
    ('Le paiement', 'Il passe entièrement par Apple. Wa’y ne voit ni ton nom ni ta carte.'),
    ('Une question ?', 'Écris-nous, on te répond par mail.<br>' + c)) + wnav('confidentialite'), 'fr')

page('way/privacy.html', 'Privacy', 'Wa’y', *way, '<p>Last updated: 27 December 2026.</p><p>Wa’y is published by Mohamed Angar, sole trader, France.</p>' + q(
    ('No account, no ads', 'Wa’y never asks for your name or address and tracks no one. Your progress, favourites and settings stay on your iPhone.'),
    ('Your voice', 'It is only used to follow your recitation. Apple does the recognition and may receive the sound over the Internet. With “Offline” in Settings, it stays on the iPhone. Wa’y records nothing.'),
    ('Your location', 'It is used to work out prayer times and the qibla, on the iPhone. It is sent to no one. If you look for mosques around you, it is passed to Apple Maps.'),
    ('The recitations', 'They come from the Internet. The site that hosts them sees the address of your connection, as any website does.'),
    ('Payment', 'It goes entirely through Apple. Wa’y sees neither your name nor your card.'),
    ('A question?', 'Write to us and we will reply by email.<br>' + c)) + wnav('privacy'), 'en')

page('way/khususiya.html', 'الخصوصية', 'وعي', *way, '<p>آخر تحديث: 27 ديسمبر 2026.</p><p>ينشر تطبيق وعي محمد أنغار (Mohamed Angar)، فرنسا.</p>' + q(
    ('بلا حساب وبلا إعلانات', 'لا يطلب وعي اسمك ولا عنوانك ولا يتتبع أحدًا. يبقى تقدّمك ومفضلاتك وإعداداتك على الآيفون.'),
    ('صوتك', 'يُستخدم لمتابعة تلاوتك فقط. تتولى Apple التعرف على الصوت وقد يصلها عبر الإنترنت. وعند اختيار «دون إنترنت» في الإعدادات يبقى على الآيفون. لا يسجّل وعي شيئًا.'),
    ('موقعك', 'يُستخدم لحساب مواقيت الصلاة والقبلة على الآيفون، ولا يُرسل إلى أحد. وإن بحثت عن المساجد القريبة فإنه يُمرَّر إلى خرائط Apple.'),
    ('التلاوات', 'تأتي من الإنترنت. ويرى الموقع المستضيف عنوان اتصالك كأي موقع آخر.'),
    ('الدفع', 'يتم كله عبر Apple. لا يرى وعي اسمك ولا بطاقتك.'),
    ('هل لديك سؤال؟', 'راسلنا وسنجيبك بالبريد.<br>' + c)) + wnav('khususiya'), 'ar')

page('index.html', 'Nos applications', 'Mohamed Angar', *fg, '<h2><a href="fondagraph/">FondaGraph</a></h2><p>Les annonces économiques officielles, expliquées simplement.</p><h2><a href="emv/">Electro Meca View</a></h2><p>Comprendre et suivre sa voiture ou sa moto.</p>')
