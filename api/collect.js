export default async function handler(req, res) {
  const BASE = "https://www.bingoemcasa19.com/sb-app/api/sportsbook";
  const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)";

  try {
    // 1. Auth
    const authRes = await fetch(`${BASE}/v2/auth/anonymous`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "User-Agent": UA },
      body: "{}"
    });
    const authData = await authRes.json();
    const jwt = authData.jwt;

    // 2. Fetch events
    const evRes = await fetch(`${BASE}/v2/sportsdata/events?locale=br-pt&sportIds=234`, {
      headers: { "Authorization": `Bearer ${jwt}`, "User-Agent": UA }
    });
    const evData = await evRes.json();
    const events = evData.Events || evData.events || [];

    // 3. Compact
    const compact = events.map(ev => {
      const home = (ev.Participants || []).find(p => p.VenueRole === "Home");
      const away = (ev.Participants || []).find(p => p.VenueRole === "Away");
      const stream = (ev.Metadata || {}).StreamURL || "";
      const ch = stream ? stream.split("/").pop() : "";
      const sc = ev.Score || {};
      const lgs = ev.LiveGameState || {};
      return {
        id: ev._id,
        ch,
        league: ev.LeagueName,
        name: ev.EventName,
        start: ev.StartEventDate,
        home: { id: (home||{})._id, name: (home||{}).Name },
        away: { id: (away||{})._id, name: (away||{}).Name },
        score: { h: sc.HomeScore, a: sc.AwayScore },
        clock: lgs.GameTime,
        part: lgs.GamePart,
        suspended: ev.IsSuspended
      };
    });

    const rec = {
      t: new Date().toISOString(),
      n: compact.length,
      events: compact
    };

    // 4. Return data (Vercel will log it)
    res.status(200).json({ ok: true, count: compact.length, data: rec });

  } catch (err) {
    res.status(500).json({ ok: false, error: err.message });
  }
}
