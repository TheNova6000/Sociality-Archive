// WHICH INDIAN STATE IS AN ARTICLE ABOUT? Used by utils/topics.js.
// First the paper's own section in the link (/states/kerala, /city/lucknow), then names in the headline.
// Every answer can be traced to one word.

// Each state with its cities and other names that point to it. "|" means "or".
const STATES = {
  "Andhra Pradesh": "andhra|vijayawada|visakhapatnam|vizag|tirupati|tirupathi|tirumala|amaravati|guntur|nellore|kurnool|rajahmundry|kakinada|anantapur|kadapa|naidu",
  "Arunachal Pradesh": "arunachal|itanagar|tawang",
  "Assam": "guwahati|dibrugarh|silchar|jorhat|tezpur|kaziranga",
  "Bihar": "patna|gaya|muzaffarpur|bhagalpur|darbhanga",
  "Chhattisgarh": "raipur|bilaspur|bastar|durg|bhilai|jagdalpur",
  "Goa": "panaji|margao|vasco da gama",
  "Gujarat": "ahmedabad|surat|vadodara|rajkot|gandhinagar|bhavnagar|jamnagar",
  "Haryana": "gurgaon|gurugram|faridabad|panipat|rohtak|hisar|karnal|ambala",
  "Himachal Pradesh": "himachal|shimla|manali|dharamshala|kullu|mandi",
  "Jharkhand": "ranchi|jamshedpur|dhanbad|bokaro",
  "Karnataka": "bengaluru|bangalore|mysuru|mysore|mangaluru|mangalore|hubballi|hubli|belagavi|kalaburagi|ballari|shivamogga|udupi|siddaramaiah",
  "Kerala": "kochi|thiruvananthapuram|kozhikode|thrissur|kollam|kannur|palakkad|malappuram|kottayam|alappuzha|wayanad|sabarimala",
  "Madhya Pradesh": "bhopal|indore|gwalior|jabalpur|ujjain",
  "Maharashtra": "mumbai|pune|nagpur|nashik|thane|navi mumbai|kolhapur|aurangabad|chhatrapati sambhajinagar|solapur|fadnavis",
  "Manipur": "imphal|churachandpur",
  "Meghalaya": "shillong|tura",
  "Mizoram": "aizawl",
  "Nagaland": "kohima|dimapur",
  "Odisha": "bhubaneswar|cuttack|puri|rourkela|sambalpur|berhampur",
  "Punjab": "ludhiana|amritsar|jalandhar|patiala|mohali|bathinda",
  "Rajasthan": "jaipur|jodhpur|udaipur|kota|ajmer|bikaner",
  "Sikkim": "gangtok",
  "Tamil Nadu": "tamilnadu|chennai|madurai|coimbatore|tiruchi|tiruchirapalli|tiruchirappalli|trichy|salem|vellore|thoothukudi|tirunelveli|ooty|stalin",
  "Telangana": "hyderabad|secunderabad|cyberabad|rachakonda|warangal|hanamkonda|nizamabad|karimnagar|khammam|nalgonda|mahabubnagar|adilabad|medak|" +
    "sangareddy|siddipet|rangareddy|ranga reddy|medchal|suryapet|mancherial|jagtial|kamareddy|vikarabad|nagarkurnool|wanaparthy|gadwal|bhadrachalam|" +
    "kothagudem|mulugu|bhupalpally|peddapalli|nirmal|narayanpet|jangaon|yadadri|bhongir|asifabad|sircilla|ramagundam|gachibowli|kukatpally|charminar|" +
    "ghmc|hydraa|tgsrtc|hmwssb|brs|ktr|kcr|revanth",
  "Tripura": "agartala",
  "Uttar Pradesh": "lucknow|kanpur|varanasi|allahabad|prayagraj|agra|noida|greater noida|ghaziabad|meerut|bareilly|ayodhya|gorakhpur|aligarh|yogi adityanath",
  "Uttarakhand": "dehradun|haridwar|rishikesh|nainital|haldwani",
  "West Bengal": "bengal|kolkata|siliguri|howrah|darjeeling|asansol|durgapur|mamata",
  "Chandigarh": "",
  "Delhi": "",
  "Jammu and Kashmir": "jammu|kashmir|srinagar|jammu and kashmir",
  "Ladakh": "leh|kargil",
  "Lakshadweep": "kavaratti",
  "Dadra and Nagar Haveli and Daman and Diu": "daman|silvassa",
  "Puducherry": "pondicherry",
  "Andaman and Nicobar": "andaman|port blair",
};
const STATE_NAMES = Object.keys(STATES);

const TWO_MEANINGS = new Set(["mandi", "salem", "gaya", "tura", "kota", "leh"]); // fine as a section, unsure in a headline

// Link section -> state, like "andhra-pradesh" or "lucknow"
const BY_SECTION = new Map([["new-delhi", "Delhi"], ["delhi-ncr", "Delhi"]]);
// [state, pattern] pairs for headlines
const NAMES = [];
for (const [state, places] of Object.entries(STATES)) {
  const all = [state.toLowerCase(), ...places.split("|").filter(Boolean)];
  for (const place of all) BY_SECTION.set(place.replace(/ /g, "-"), state);
  if (state !== "Delhi") NAMES.push([state, new RegExp(String.raw`\b(?:${all.filter((p) => !TWO_MEANINGS.has(p)).join("|")})\b`, "i")]);
}
// "Delhi" alone often means the national government, so the city needs a second word, like "Delhi police".
NAMES.push(["Delhi", /\b(?:delhi (?:police|airport|cm|government|govt|metro|high court|hc|aqi|weather|pollution|riots?|assembly|university|fog|air)|delhi-ncr|(?:in|across|blankets) delhi)\b/i]);

// "/city/lucknow/..." or "/cities/delhi-news/..." -> the state
function stateOfSections(parts) {
  for (const part of parts) {
    const state = BY_SECTION.get(part) || BY_SECTION.get(part.replace(/-news$/, ""));
    if (state) return state;
  }
  return null;
}

// The state named first in the headline
function stateOfTitle(title) {
  let best = null;
  let at = Infinity; // the position of the earliest name so far
  for (const [state, pattern] of NAMES) {
    if (state === "Punjab" && /\bpakistan\w*\b/i.test(title)) continue; // the other Punjab
    const place = title.search(pattern);
    if (place >= 0 && place < at) [best, at] = [state, place];
  }
  return best;
}

module.exports = { STATE_NAMES, stateOfSections, stateOfTitle };
