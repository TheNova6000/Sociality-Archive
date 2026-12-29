// Builds Sociality-Backend.pptx.  Run:  node make_slides.js <pptxgenjs folder> <apply_theme.js> <folder with home.png, day.png>
const [, , LIB, APPLY, PICS] = process.argv;
const pptxgen = require(LIB);
const { applyTheme } = require(APPLY);
const T = { name: "Sociality", headFontFace: "Cambria", bodyFontFace: "Calibri", colors: {
  dk1: "1B2340", lt1: "FFFFFF", dk2: "4D5A78", lt2: "EAF1FA", accent1: "3D5A99", accent2: "7CB9E8", accent3: "C9DDF2", accent4: "16204A", accent5: "5B7DB8", accent6: "A9C6E8", hlink: "3D5A99", folHlink: "4D5A78" } };
const p = new pptxgen(), C = p.SchemeColor, S = p.ShapeType;
p.layout = "LAYOUT_WIDE"; p.title = "Sociality Archive: backend"; p.theme = { headFontFace: T.headFontFace, bodyFontFace: T.bodyFontFace };
const INK = C.text1, SOFT = C.text2, PALE = C.background2, WHITE = C.background1, BLUE = C.accent1, SKY = C.accent2, NIGHT = C.accent4;
const ph = (name, type, x, y, w, h, o) => ({ placeholder: { options: { name, type, x, y, w, h, margin: 0, align: "left", ...o }, text: "" } });
const LOGO = "../../../website/public/logo.jpg";
p.defineSlideMaster({ title: "COVER", background: { color: NIGHT }, objects: [
  ph("title", "title", 0.9, 2.5, 8.6, 1.3, { fontSize: 60, bold: true, color: WHITE, valign: "middle" }),
  ph("sub", "body", 0.9, 3.9, 8.6, 0.9, { fontSize: 24, color: C.accent3, valign: "top" }),
  ph("team", "body", 0.9, 5.6, 9, 1.1, { fontSize: 16, color: WHITE, valign: "top" })] });
p.defineSlideMaster({ title: "TOPIC", background: { color: NIGHT }, objects: [
  ph("num", "body", 0.9, 1.7, 3.2, 3.6, { fontSize: 200, bold: true, color: SKY, valign: "middle", fontFace: "+mj-lt" }),
  ph("title", "title", 4.4, 2.5, 8.1, 1.3, { fontSize: 50, bold: true, color: WHITE, valign: "bottom" }),
  ph("sub", "body", 4.4, 3.95, 8, 1.1, { fontSize: 22, color: C.accent3, valign: "top" })] });
p.defineSlideMaster({ title: "CONTENT", background: { color: WHITE }, slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: SOFT, align: "right" }, objects: [
  { text: { text: "Sociality Archive", options: { x: 0.6, y: 7.0, w: 4, h: 0.3, margin: 0, fontSize: 11, color: SOFT } } },
  ph("title", "title", 0.6, 0.45, 12.1, 0.85, { fontSize: 36, bold: true, color: INK, valign: "middle" })] });

const TOPICS = ["Abstract", "Introduction", "Problem Statement", "Literature Review", "Methodology", "Implementation", "Results", "Future Scope and Limitations", "Conclusion"];
let sec = "Cover";
const topic = (n, sub, notes) => {
  sec = `${n}. ${TOPICS[n - 1]}`; p.addSection({ title: sec });
  const s = p.addSlide({ masterName: "TOPIC", sectionTitle: sec });
  s.addText(String(n), { placeholder: "num" }); s.addText(TOPICS[n - 1], { placeholder: "title" }); s.addText(sub, { placeholder: "sub" }); s.addNotes(notes);
};
const slide = (title, notes) => { const s = p.addSlide({ masterName: "CONTENT", sectionTitle: sec }); s.addText(title, { placeholder: "title" }); s.addNotes(notes); return s; };
let id = 0;
const txt = (s, t, x, y, w, h, o = {}) => s.addText(t, { x, y, w, h, margin: 0, isTextBox: true, fontSize: 16, color: INK, valign: "top", objectName: `Text ${++id}`, ...o });
const box = (s, x, y, w, h, fill = PALE) => s.addShape(S.roundRect, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill }, objectName: `Panel ${++id}` });
const dot = (s, n, x, y, d = 0.5, fill = BLUE) => s.addText(String(n), { shape: S.ellipse, isTextBox: true, x, y, w: d, h: d, margin: 0, fill: { color: fill }, color: WHITE, bold: true, fontSize: 16, align: "center", valign: "middle", objectName: `Number ${++id}` });
const arrow = (s, x, y, w = 0.4) => s.addShape(S.rightArrow, { x, y, w, h: 0.32, fill: { color: SKY }, line: { color: SKY }, objectName: `Arrow ${++id}` });
const card = (s, x, y, w, h, head, body, o = {}) => { box(s, x, y, w, h, o.fill || PALE); txt(s, head, x + 0.3, y + 0.25, w - 0.6, 0.4, { bold: true, fontSize: 20, color: o.dark ? WHITE : BLUE }); txt(s, body, x + 0.3, y + 0.75, w - 0.6, h - 0.95, { fontSize: o.size || 18, color: o.dark ? WHITE : INK }); };
const code = (s, lines, x, y, w, h, size = 14) => { box(s, x, y, w, h, NIGHT); txt(s, lines.join("\n"), x + 0.3, y + 0.25, w - 0.6, h - 0.5, { fontFace: "Courier New", fontSize: size, color: WHITE, valign: "middle" }); };
const table = (s, head, rows, x, y, w, colW, o = {}) => s.addTable([head.map((t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: BLUE } } })), ...rows.map((r) => r.map((t, i) => ({ text: t, options: { bold: i === 0, color: INK } })))],
  { x, y, w, colW, fontSize: o.size || 15, rowH: o.rowH || 0.5, valign: "middle", margin: [0.05, 0.12, 0.05, 0.12], border: { type: "solid", pt: 1, color: C.accent3 }, objectName: `Table ${++id}` });

// 1 cover
p.addSection({ title: sec });
let s = p.addSlide({ masterName: "COVER", sectionTitle: sec });
s.addText("Sociality Archive", { placeholder: "title" });
s.addText("A backend for news arranged by event, not by article", { placeholder: "sub" });
s.addText([{ text: "Backend Development Fundamentals", options: { breakLine: true } }, { text: "Team: add the six names and roll numbers here" }], { placeholder: "team" });
s.addShape(S.ellipse, { x: 9.9, y: 2.3, w: 2.6, h: 2.6, fill: { color: WHITE }, line: { color: SKY, width: 5 }, objectName: "Logo ring" });
s.addImage({ path: LOGO, x: 10.45, y: 2.85, w: 1.5, h: 1.5, altText: "Sociality logo" });
s.addNotes("PERSON 1\nGood morning. We are six students and our project is Sociality Archive. We present its backend: how news is stored, served and protected. Each of us explains the part we studied.");

// 2-3 abstract
topic(1, "The whole project in one minute", "PERSON 1\nFirst, a short summary of the whole project.");
s = slide("Many reports, one story", "PERSON 1\nMany papers report the same happening. Sociality puts these articles together into one event. Our backend is an Express API on MongoDB Atlas. News is public. Users can register, choose tags and save stories. The numbers on the right are the state of our database on 29 December 2026.");
txt(s, [{ text: "News sites show the same happening many times. Sociality groups those articles into one event.", options: { breakLine: true } }, { text: "The backend is a REST API built with Node.js, Express and MongoDB Atlas.", options: { breakLine: true } }, { text: "Everybody can read, filter and search the news. Registered users choose tags, get their own feed and save stories. An admin manages the users." }], 0.6, 1.75, 6.1, 4.4, { fontSize: 20, paraSpaceAfter: 14 });
[["41,561", "articles"], ["26,201", "events"], ["21", "API routes"], ["2", "roles: user and admin"]].forEach(([n, l], i) => { const x = 7.3 + (i % 2) * 2.8, y = 1.75 + Math.floor(i / 2) * 2.45; box(s, x, y, 2.5, 2.15); txt(s, n, x, y + 0.45, 2.5, 0.8, { fontSize: 40, bold: true, color: BLUE, align: "center", fontFace: "+mj-lt" }); txt(s, l, x + 0.15, y + 1.35, 2.2, 0.5, { fontSize: 16, align: "center", color: SOFT }); });

// 4-5 introduction
topic(2, "What an event is, and why it helps the reader", "PERSON 1\nBefore the code, one idea must be clear: what is an event?");
s = slide("An event joins all reports of one happening", "PERSON 1\nThis is a real example from our database, 24 December. 22 articles from 19 papers report the same news. On a normal site the reader sees 22 headlines. Here it is one event, with all its articles inside. A Python program does the grouping. The backend reads the result and serves it.");
["The Hindu", "Times of India", "NDTV", "... 19 papers in all"].forEach((t, i) => { box(s, 0.6, 1.8 + i * 1.12, 3.6, 0.88); txt(s, t, 0.85, 1.8 + i * 1.12, 3.1, 0.88, { fontSize: 18, valign: "middle" }); });
arrow(s, 4.6, 3.75, 0.9);
box(s, 5.9, 1.8, 6.8, 4.24, NIGHT);
txt(s, "ONE EVENT", 6.3, 2.15, 6, 0.35, { fontSize: 14, bold: true, color: SKY });
txt(s, "SpaceX says it slowed Starlink in Ukraine over unauthorized drone use", 6.3, 2.6, 6, 1.4, { fontSize: 26, bold: true, color: WHITE, fontFace: "+mj-lt" });
[["22", "articles"], ["19", "papers"], ["1", "story to read"]].forEach(([n, l], i) => { txt(s, n, 6.3 + i * 2.05, 4.35, 1.9, 0.75, { fontSize: 40, bold: true, color: WHITE, fontFace: "+mj-lt" }); txt(s, l, 6.3 + i * 2.05, 5.15, 1.9, 0.4, { fontSize: 16, color: C.accent3 }); });

// 6-7 problem
topic(3, "What is missing on normal news sites", "PERSON 6\nNow the problem we wanted to solve.");
s = slide("Readers get repetition instead of an overview", "PERSON 6\nThree problems on the left, and our answer to each on the right. The last one is the reason for accounts: tags and saved stories belong to one person, so the server must know who is asking.");
[["The same news again and again", "Dozens of articles tell one happening.", "Group them into one event and serve it by API"], ["Hard to find what matters to me", "All topics and places are mixed.", "Filter by day, topic, area and state; search"], ["No personal place", "The site does not know the reader.", "Accounts with tags, own feed and saved stories"]].forEach(([a, b, c], i) => { const y = 1.75 + i * 1.7; box(s, 0.6, y, 5.6, 1.4); txt(s, a, 0.9, y + 0.22, 5.1, 0.4, { bold: true, fontSize: 20 }); txt(s, b, 0.9, y + 0.72, 5.1, 0.5, { color: SOFT }); arrow(s, 6.4, y + 0.54, 0.5); box(s, 7.1, y, 5.6, 1.4, BLUE); txt(s, c, 7.4, y, 5.0, 1.4, { fontSize: 20, bold: true, color: WHITE, valign: "middle" }); });

// 8-10 literature
topic(4, "What others found, and what we took from it", "PERSON 4\nWe looked at two kinds of sources: research on grouping news, and official guides for building backends.");
s = slide("Research can group news very well", "PERSON 4\nThese systems were tested on the same public news data. The score is B-cubed F1; 100 is perfect. newsLens was scored by Staykovski and colleagues. Important: these are THEIR results on full article texts, not ours. What we learned: simple word counting, called TF-IDF, already does most of the work. So our Python program uses rules and word comparison, not a language model.");
s.addChart(p.charts.BAR, [{ name: "B-cubed F1", labels: ["newsLens 2017", "Miranda et al. 2018", "Linger & Hajaiej 2020", "Staykovski et al. 2019", "Saravanakumar et al. 2021"], values: [89.8, 92.4, 93.9, 94.4, 94.8] }], { x: 0.6, y: 1.6, w: 7.6, h: 4.9, barDir: "bar", chartColors: [T.colors.accent1], barGapWidthPct: 45, showTitle: true, title: "Score on the same news data (B-cubed F1, 100 = perfect)", titleFontSize: 14, titleColor: SOFT, titleFontFace: "+mn-lt", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: INK, catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: INK, catAxisOrientation: "maxMin", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 105, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, altText: "Bar chart of published clustering scores from 89.8 to 94.8" });
card(s, 8.6, 1.75, 4.1, 2.2, "What we learned", "Counting words cleverly (TF-IDF) does most of the work. Alone it reached 93.9.");
card(s, 8.6, 4.25, 4.1, 2.2, "Not our scores", "These are published results on full texts. We use them as a guide.");
s = slide("Official guides shaped the backend", "PERSON 4\nEach row is a source, what it says, and what we do because of it. JWT is an open standard, RFC 7519. bcrypt was published by Provos and Mazieres in 1999.");
table(s, ["Source", "What it says", "What we do"], [["MongoDB manual: unbounded arrays", "A document can hold 16 MB; growing lists are a mistake", "Articles have their own collection"], ["Express security guide", "Never trust what the user sends", "Check every input before the database"], ["Express database guide", "Express 5 sends errors of async code to the error handler", "try/catch in controllers, one error handler"], ["RFC 7519: JSON Web Token (2015)", "A signed token can prove who is asking", "Login gives a token for one hour"], ["Provos & Mazières 1999: bcrypt", "Password hashing should be slow on purpose", "Save only the bcrypt hash"]], 0.6, 1.7, 12.1, [4.1, 4.2, 3.8], { rowH: 0.78, size: 16 });

// 11-15 methodology
topic(5, "How the data and a request travel", "PERSON 6\nNow our method: first the way of the news, then the way of one request.");
s = slide("News travels from the papers to the reader", "PERSON 6\nA collector reads public feeds. A Python program cleans the articles and groups them. The import writes the result to MongoDB Atlas, only what is new or changed. Our Express API reads it, and the React website shows it. Today we explain the dark part: the API with its database.");
[["Collect", "Python reads the public feeds of the papers"], ["Group", "Python puts reports of one happening together"], ["Store", "MongoDB Atlas keeps events, articles and users"], ["Serve", "Express API answers with JSON"], ["Show", "React website for the reader"]].forEach(([a, b], i) => { const x = 0.6 + i * 2.5, on = i === 2 || i === 3; box(s, x, 2.2, 2.1, 3.2, on ? NIGHT : PALE); dot(s, i + 1, x + 0.25, 2.45, 0.5, on ? SKY : BLUE); txt(s, a, x + 0.25, 3.15, 1.7, 0.45, { bold: true, fontSize: 22, color: on ? WHITE : INK }); txt(s, b, x + 0.25, 3.7, 1.7, 1.5, { color: on ? WHITE : SOFT }); if (i < 4) arrow(s, x + 2.13, 3.64, 0.34); });
txt(s, "Dark: the part we present today", 0.6, 5.75, 8, 0.4, { color: SOFT });
s = slide("Every request takes the same path", "PERSON 1\nserver.js finds the right route file. The route names the function. On protected routes, middleware checks the token and the role. The controller does the work and asks the model. The model talks to MongoDB. The answer goes back as JSON. This is MVC: our view is the React website. Demo: open /api/events in the browser.");
[["server.js", "finds the route file"], ["routes", "URL to function"], ["middlewares", "token? role?"], ["controllers", "do the work"], ["models", "ask MongoDB"]].forEach(([a, b], i) => { const x = 0.6 + i * 2.5; box(s, x, 1.8, 2.1, 1.7, i === 2 ? BLUE : PALE); txt(s, a, x + 0.1, 2.15, 1.9, 0.45, { bold: true, fontSize: 20, align: "center", color: i === 2 ? WHITE : INK }); txt(s, b, x + 0.1, 2.7, 1.9, 0.4, { align: "center", color: i === 2 ? WHITE : SOFT }); if (i < 4) arrow(s, x + 2.13, 2.49, 0.34); });
card(s, 0.6, 4.0, 3.83, 2.5, "Model", "models/ describes the data and reads or writes it in MongoDB.", { size: 20 });
card(s, 4.73, 4.0, 3.83, 2.5, "View", "We send JSON. The React website shows it.", { size: 20 });
card(s, 8.87, 4.0, 3.83, 2.5, "Controller", "controllers/ reads the request, asks the model and sends the answer.", { size: 20 });
s = slide("Three collections hold everything", "PERSON 5\nOne event has many articles. Each article has the field event with the id of its story. A user saves only the ids of stories, not copies, because a copy would get old. The link of an article is its id, so no article is saved twice.");
[["users", ["name, email", "password (hash)", "role, isActive", "topics, areas", "savedEvents"]], ["events", ["title", "first, last (time)", "size (articles)", "topic, area, state", "papers"]], ["articles", ["_id = the link", "title, excerpt", "published", "source, owner", "event"]]].forEach(([n, f], i) => { const x = 0.6 + i * 4.4; box(s, x, 1.75, 3.3, 3.75); txt(s, n, x + 0.3, 1.98, 2.7, 0.45, { bold: true, fontSize: 24, color: BLUE, fontFace: "+mj-lt" }); txt(s, f.map((t, k) => ({ text: t, options: { breakLine: k < f.length - 1, bold: t === "savedEvents" || t === "event" } })), x + 0.3, 2.6, 2.7, 2.7, { fontSize: 18, paraSpaceAfter: 7 }); if (i < 2) { s.addShape(i ? S.leftArrow : S.rightArrow, { x: x + 3.45, y: 3.45, w: 0.8, h: 0.32, fill: { color: SKY }, line: { color: SKY }, objectName: `Link ${++id}` }); } });
txt(s, "A user saves the ids of many events", 0.6, 5.8, 5.4, 0.4, { color: SOFT }); txt(s, "One event has many articles; each article names its event", 7.0, 5.8, 5.7, 0.4, { color: SOFT, align: "right" });
s = slide("A token proves who is asking", "PERSON 2\nThe user sends the password only once, at login. The server checks it against the hash and gives a signed token for one hour. After that, each request carries the token. It is like a wristband at a festival. The three boxes show who may do what.");
[["Register", "The password becomes a bcrypt hash"], ["Log in", "The hash is compared, a token is made"], ["Ask", "The token goes along in the header"], ["Check", "The server verifies the signature"]].forEach(([a, b], i) => { const x = 0.6 + i * 3.12; dot(s, i + 1, x, 1.75); txt(s, a, x + 0.65, 1.75, 2.2, 0.5, { bold: true, fontSize: 22, valign: "middle" }); txt(s, b, x + 0.65, 2.35, 2.1, 0.9, { color: SOFT }); });
card(s, 0.6, 3.75, 3.83, 2.75, "Everybody", "Reads events and articles, searches, uses the filters and the calendar. No login.", { size: 18 });
card(s, 4.73, 3.75, 3.83, 2.75, "Logged-in user", "Own profile and tags, own feed, saved stories, change password.", { size: 18 });
card(s, 8.87, 3.75, 3.83, 2.75, "Admin", "Sees all users, changes a role, switches an account off, deletes it.", { size: 18, fill: BLUE, dark: true });

// 16-23 implementation
topic(6, "The code, one part at a time", "PERSON 2\nNow the implementation. We show the most important lines.");
s = slide("Five libraries and a clear folder structure", "PERSON 2\nWe use five libraries, each for one job. The folders follow MVC, so everybody knows where to look. Secrets are in .env and not in the code.");
code(s, ["backend/", "  package.json", "  src/", "    server.js", "    routes/", "    middlewares/", "    controllers/", "    models/"], 0.6, 1.75, 4.7, 4.75, 24);
table(s, ["Library", "What it does for us"], [["express", "Server, routes and middleware"], ["mongoose", "Schemas and queries for MongoDB"], ["jsonwebtoken", "Makes and checks the login token"], ["bcryptjs", "Hashes the passwords"], ["dotenv", "Reads the secrets from .env"]], 5.8, 1.75, 6.9, [2.3, 4.6], { rowH: 0.79, size: 18 });
s = slide("Login compares a hash and signs a token", "PERSON 2\nLine by line: find the user; compare the typed password with the hash; if it is wrong, answer 400 with the same message as for an unknown email, so nobody can find out which emails exist. Then sign a token with id and role. Demo in Postman: register, show the hash in Atlas, log in and copy the token.");
code(s, ["const isPasswordValid =", "  await bcrypt.compare(password, user.password)", "if (!isPasswordValid) {", "  return res.status(400)", "    .json({message: 'Invalid credentials'})", "}", "", "const token = jwt.sign(", "  {id: user._id, role: user.role},", "  process.env.JWT_SECRET,", "  {expiresIn: '1h'},", ")"], 0.6, 1.75, 7.3, 4.75, 17);
[["Never the password", "The database holds only a hash. It can't be turned back."], ["One message for both mistakes", "Nobody learns which emails are registered."], ["One hour", "A stolen token does not work forever."]].forEach(([a, b], i) => { const y = 1.75 + i * 1.65; dot(s, i + 1, 8.4, y); txt(s, a, 9.1, y, 3.6, 0.5, { bold: true, fontSize: 18, valign: "middle" }); txt(s, b, 9.1, y + 0.55, 3.6, 0.8, { color: SOFT }); });
s = slide("Two middlewares guard the routes", "PERSON 3\nRead the route from left to right, like doors. First: who are you? Second: what may you do? Only then the controller runs. 401 means I don't know you. 403 means you may not. We write the check once and use it on eleven routes. Demo in Postman: without a token 401, changed token 403, normal user on the user list 403, admin sees the list.");
code(s, ["router.get('/', authenticateToken, authorizeRoles(['admin']), getAllUsers)"], 0.6, 1.75, 12.1, 0.95, 18);
card(s, 0.6, 3.05, 3.83, 3.45, "authenticateToken", "Who are you?\n\nTakes the token from the header and verifies it. Puts id and role on req.user.\n\nNo token: 401", { size: 18 });
card(s, 4.73, 3.05, 3.83, 3.45, "authorizeRoles", "What may you do?\n\nLooks whether the role is in the allowed list.\n\nWrong role: 403", { size: 18 });
card(s, 8.87, 3.05, 3.83, 3.45, "getAllUsers", "Do the work\n\nReads the users without their password hash.\n\nFine: 200", { size: 18, fill: NIGHT, dark: true });
s = slide("Users can be read, changed and deleted", "PERSON 4\nCRUD: create, read, update, delete. For my own account we take the id from the token, so nobody can change another person. The admin takes the id from the URL. We list exactly which fields may change; else somebody could write a password without hashing. Saved stories use $addToSet, so two clicks save a story only once. Demo: change the tags, then show the feed.");
table(s, ["Action", "Method", "Mongoose", "Example in our code"], [["Create", "POST", "save()", "Register an account"], ["Read", "GET", "find(), findById()", "My profile; list of users for the admin"], ["Update", "PUT", "findByIdAndUpdate()", "Change my tags; admin switches an account off"], ["Delete", "DELETE", "findByIdAndDelete()", "Delete my account"], ["Save a story", "POST", "$addToSet", "Adds the id to my list, never twice"]], 0.6, 1.75, 12.1, [2.1, 1.5, 3.3, 5.2], { rowH: 0.6, size: 17 });
txt(s, [{ text: "My account: ", options: { bold: true } }, { text: "id from the token.   " }, { text: "Admin: ", options: { bold: true } }, { text: "id from the URL.   " }, { text: "Password hash: ", options: { bold: true } }, { text: "never sent." }], 0.6, 5.85, 12.1, 0.5, { fontSize: 18, color: BLUE });
s = slide("One function filters, sorts and pages the news", "PERSON 5\nWe start with an empty filter and add only what was asked. The day needs care: the database has UTC time, India is 5 hours 30 minutes ahead. So 24 December in India starts on 23 December at 18:30 UTC. We show 10 events on a page. Page 3 means: skip 20, take 10. Demo: /api/events?topic=sports&page=2.");
code(s, ["const filter = {}", "if (topic) {", "  filter.topic = topic", "}", "...", "Event.find(filter)", "  .sort(sort)", "  .skip((page - 1) * limit)", "  .limit(limit)"], 0.6, 1.75, 5.7, 4.75, 21);
card(s, 6.7, 1.75, 6.0, 1.4, "Filter", "Topic, area, state and day. Nothing asked: everything.");
card(s, 6.7, 3.42, 6.0, 1.4, "Indian day", "24 December starts on 23 December, 18:30 UTC.");
card(s, 6.7, 5.1, 6.0, 1.4, "Pages", "Page 3: (3 − 1) × 10 = skip 20, then take 10.");
s = slide("Your Feed reuses the same function", "PERSON 5\nThe tags are saved in the user's document. The website reads them from the profile and makes one button for each. A click calls the same function with this one tag. So there is no second function with the same code. Tags are never mixed: Tech shows tech news from everywhere, India shows all news from India. Demo: two users with different tags.");
[["1", "Profile", "The website gets my tags with my token"], ["2", "Buttons", "One button for each tag"], ["3", "Click", "The normal news with one filter"]].forEach(([n, a, b], i) => { const x = 0.6 + i * 4.14; box(s, x, 1.75, 3.83, 1.75); dot(s, n, x + 0.25, 2.0); txt(s, a, x + 0.95, 2.0, 2.7, 0.5, { bold: true, fontSize: 20, valign: "middle" }); txt(s, b, x + 0.95, 2.55, 2.7, 0.75, { color: SOFT }); });
table(s, ["Button", "Request to the API"], [["Tech", "/api/events?day=2026-12-29&kind=stories&topic=tech"], ["India", "/api/events?day=2026-12-29&kind=stories&area=national"]], 0.6, 3.95, 12.1, [2.2, 9.9], { rowH: 0.65, size: 18 });
txt(s, "No extra backend code: one function for the home page, the day page and the feed.", 0.6, 6.2, 12.1, 0.4, { fontSize: 18, bold: true, color: BLUE });
s = slide("Search finds every word, in any order", "PERSON 6\nWe split the text into words and make one condition for each. $and means all must be true. The option i ignores capital letters. The order of the words does not matter. Known limit: we look for letters, so art also finds party. Demo: search hyderabad metro in small and in capital letters.");
code(s, ["// q = 'Hyderabad metro'", "$and: [", "  {title: {$regex: 'Hyderabad',", "           $options: 'i'}},", "  {title: {$regex: 'metro',", "           $options: 'i'}},", "]"], 0.6, 1.75, 6.4, 3.4, 20);
[["Split", "One condition for each word"], ["Match", "All words must be in the title"], ["Ignore capitals", "METRO and metro are the same"], ["Sort", "The newest 20 results first"]].forEach(([a, b], i) => { const y = 1.75 + i * 1.22; dot(s, i + 1, 7.5, y); txt(s, a, 8.2, y, 4.5, 0.5, { bold: true, fontSize: 20, valign: "middle" }); txt(s, b, 8.2, y + 0.5, 4.5, 0.45, { color: SOFT }); });
box(s, 0.6, 5.45, 6.4, 1.05); txt(s, "Found: “Metro work begins in Hyderabad”, although the words stand in another order.", 0.9, 5.45, 5.8, 1.05, { valign: "middle" });

// 24-26 results
topic(7, "What works today, and how fast", "PERSON 3\nNow what came out of it.");
s = slide("The API runs a complete news website", "PERSON 3\nBoth pictures are the real website, which gets everything from our API. Left the home page with search and filters. Right one day, with the most covered story first. Here we do the live demo: read without login, sign up with tags, open Your Feed, save a story, log in as a second user.");
[["home.png", "Home page: search and filters"], ["day.png", "One day: most covered story first"]].forEach(([f, t], i) => { const x = 0.6 + i * 6.2; s.addShape(S.rect, { x: x - 0.02, y: 1.68, w: 5.94, h: 4.14, fill: { color: WHITE }, line: { color: C.accent3, width: 1 }, objectName: `Frame ${++id}` }); s.addImage({ path: `${PICS}/${f}`, x, y: 1.7, w: 5.9, h: 4.1, altText: t }); txt(s, t, x, 6.0, 5.9, 0.4, { color: SOFT }); });
s = slide("Most answers take under 0.3 seconds", "PERSON 3\nWe asked each route 21 times on our laptop, with the database on Atlas in the internet, on the evening of 29 December. The chart shows the middle value. The calendar is not in the chart: at first it needed 3.6 seconds, because we loaded the long link of every article although we only count days. Now we load only the time, and it needs about 1 second. MongoDB could count them itself; that is the next improvement. One user at a time: we did not test many users at once. The tests check wrong passwords, false tokens, roles, filters, pages and search. Accounts are tested with a stand-in database, so tests never touch real users.");
const TIMES = JSON.parse(require("fs").readFileSync(`${PICS}/times.json`, "utf8"));
s.addChart(p.charts.BAR, [{ name: "ms", labels: TIMES.map((t) => t[0]), values: TIMES.map((t) => t[1]) }], { x: 0.6, y: 1.6, w: 7.6, h: 4.9, barDir: "bar", chartColors: [T.colors.accent1], barGapWidthPct: 45, showTitle: true, title: "Median response time in milliseconds (21 requests each)", titleFontSize: 14, titleColor: SOFT, titleFontFace: "+mn-lt", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: INK, catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: INK, catAxisOrientation: "maxMin", valAxisHidden: true, valAxisMinVal: 0, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, altText: "Bar chart of median response times" });
box(s, 8.6, 1.75, 4.1, 2.2, NIGHT); txt(s, "11 of 11", 8.9, 2.0, 3.5, 0.8, { fontSize: 40, bold: true, color: WHITE, fontFace: "+mj-lt" }); txt(s, "backend tests pass: 6 for accounts, 5 for the news", 8.9, 2.9, 3.5, 0.8, { color: C.accent3 });
card(s, 8.6, 4.25, 4.1, 2.2, "Measured, then improved", "Calendar: 3.6 seconds at first, 1.0 second since we load only the time.");

// 27-28 limits
topic(8, "What is missing, and what comes next", "PERSON 5\nNo project is finished. We say openly what is missing.");
s = slide("We know the limits and the next steps", "PERSON 5\nLeft the limits, right the step that would solve each. The grouping is automatic, so some articles are in the wrong story. A token can't be taken back before it runs out. The search reads every title; for millions of articles we would use a text index.");
table(s, ["Limitation today", "Next step"], [["The automatic grouping makes mistakes", "Readers report a wrong article, the admin checks it"], ["A token works until it runs out", "Check isActive in the middleware"], ["No “forgot password”, no email check", "Send a link by email"], ["The search reads every title", "A text index in MongoDB"], ["The calendar needs about 1 second", "Let MongoDB count the articles"], ["Runs on one laptop, no comments yet", "A server with HTTPS; comments and likes"]], 0.6, 1.75, 12.1, [5.6, 6.5], { rowH: 0.66, size: 18 });

// 29-30 conclusion
topic(9, "What we built, and what we learned", "PERSON 2\nTo finish, a short summary.");
s = slide("A secure API turns repeated news into stories", "PERSON 2\nWe built a complete REST API: public news, protected accounts, two roles, filters and search, on MongoDB Atlas. We used what we learned in the course: Express, middleware, JWT, bcrypt, Mongoose. Thank you. We are happy to answer your questions.");
[["Complete", "21 routes from the server to the database, used by a real website"], ["Protected", "Hashed passwords, signed tokens and two roles"], ["Simple", "One job for each folder; one function for home page and feed"]].forEach(([a, b], i) => card(s, 0.6 + i * 4.14, 1.75, 3.83, 2.35, a, b, { size: 18 }));
box(s, 0.6, 4.5, 12.1, 2.0, NIGHT);
txt(s, "Thank you. Your questions, please.", 1.0, 4.75, 11.3, 0.75, { fontSize: 32, bold: true, color: WHITE, fontFace: "+mj-lt", valign: "middle" });
txt(s, "Code: github.com/TheNova6000/Sociality-Archive", 1.0, 5.6, 11.3, 0.5, { fontSize: 18, color: C.accent3 });

(async () => { await p.writeFile({ fileName: "Sociality-Backend.pptx" }); await applyTheme("Sociality-Backend.pptx", T); console.log("Sociality-Backend.pptx is ready"); })();
