
import { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  LayoutDashboard,
  MapPin,
  Clock3,
  ChartNoAxesCombined,
  Wind,
  Sun,
  ArrowRight,
  Sparkles,
  Activity,
  CalendarDays,
  Navigation,
  Waves,
  ChevronRight,
  RefreshCw,
  AlertCircle,
  Thermometer,
  Droplets,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/air-quality";

const navigation = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "locations", label: "Location Explorer", icon: MapPin },
  { id: "planner", label: "Activity Planner", icon: Clock3 },
  { id: "history", label: "Air Quality History", icon: ChartNoAxesCombined },
];

const pageVariants = {
  initial: (direction) => ({
    opacity: 0,
    x: direction > 0 ? 45 : -45,
    filter: "blur(5px)",
  }),
  animate: {
    opacity: 1,
    x: 0,
    filter: "blur(0px)",
    transition: { duration: 0.55, ease: "easeOut" },
  },
  exit: (direction) => ({
    opacity: 0,
    x: direction > 0 ? -35 : 35,
    filter: "blur(4px)",
    transition: { duration: 0.3, ease: "easeIn" },
  }),
};

function getGreeting() {
  const hour = new Date().getHours();

  if (hour >= 5 && hour < 12) return "Good morning.";
  if (hour >= 12 && hour < 17) return "Good afternoon.";
  if (hour >= 17 && hour < 21) return "Good evening.";
  return "Good night.";
}

function getMeasurement(measurements, parameter) {
  return measurements?.find(
    (item) => item.parameter.toLowerCase() === parameter.toLowerCase()
  );
}

function formatTimestamp(timestamp) {
  if (!timestamp) return "Timestamp unavailable";

  const date = new Date(timestamp);

  if (Number.isNaN(date.getTime())) return "Timestamp unavailable";

  return date.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function getFreshness(timestamp) {
  if (!timestamp) return "Unknown";

  const age = Date.now() - new Date(timestamp).getTime();

  if (!Number.isFinite(age) || age < 0) return "Unknown";
  if (age <= 2 * 60 * 60 * 1000) return "Recent";
  if (age <= 6 * 60 * 60 * 1000) return "Delayed";

  return "Stale";
}

function Metric({ title, value, unit, description, index }) {
  return (
    <motion.div
      className="metric-card"
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: index * 0.04 }}
    >
      <span>{title}</span>
      <div className="metric-number">
        {value ?? "—"}
        <small>{unit}</small>
      </div>
      <p>{description}</p>
    </motion.div>
  );
}

function SectionHeading({ title, description, tag }) {
  return (
    <div className="section-heading">
      <div>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {tag && <span className="tag">{tag}</span>}
    </div>
  );
}

function DataNotice({ children }) {
  return (
    <div className="demo-notice">
      <strong>DATA STATUS</strong>
      {children}
    </div>
  );
}

function Station({ station, measurements }) {
  const pm25 = getMeasurement(measurements, "PM2.5");
  const pm10 = getMeasurement(measurements, "PM10");

  return (
    <div className="station">
      <div className="station-marker">
        <MapPin size={18} />
      </div>

      <div className="station-info">
        <strong>{station}</strong>
        <span>APPCB monitoring station · Visakhapatnam</span>
      </div>

      <div className="station-value">
        <strong>{pm25?.value ?? "—"}</strong>
        <span>PM2.5</span>
      </div>

      <div className="station-value">
        <strong>{pm10?.value ?? "—"}</strong>
        <span>PM10</span>
      </div>

      <span className="sample-label">OPENAQ</span>
    </div>
  );
}

function PollutantIntelligence({ measurements }) {
  const cards = [
    { name: "PM2.5", description: "Fine particulate matter" },
    { name: "PM10", description: "Coarse particulate matter" },
    { name: "O₃ mass", description: "Ozone concentration" },
    { name: "NO₂ mass", description: "Nitrogen dioxide" },
    { name: "NO mass", description: "Nitric oxide" },
    { name: "NOX", description: "Nitrogen oxides" },
    { name: "SO₂ mass", description: "Sulphur dioxide" },
    { name: "CO mass", description: "Carbon monoxide" },
    { name: "RH", description: "Relative humidity" },
    { name: "Temperature (C)", description: "Ambient temperature" },
    { name: "Wind speed", description: "Wind speed" },
    { name: "Wind direction", description: "Wind direction" },
  ];

  return (
    <section className="section">
      <SectionHeading
        title="Pollutant intelligence"
        description="All available measurements from the connected monitoring station."
        tag={`${measurements.length} RECORDS`}
      />

      <div className="metric-grid">
        {cards.map((card, index) => {
          const reading = getMeasurement(measurements, card.name);

          return (
            <Metric
              key={card.name}
              title={card.name}
              value={reading?.value ?? "—"}
              unit={reading?.unit || ""}
              description={
                reading
                  ? `${card.description} · ${formatTimestamp(reading.timestamp)}`
                  : `${card.description} · No reading available`
              }
              index={index}
            />
          );
        })}
      </div>
    </section>
  );
}

function Overview({ data, loading, error, onNavigate, onRefresh }) {
  const measurements = data?.measurements || [];
  const pm25 = getMeasurement(measurements, "PM2.5");
  const pm10 = getMeasurement(measurements, "PM10");

  const latestTimestamp = measurements
    .map((item) => item.timestamp)
    .filter(Boolean)
    .sort((a, b) => new Date(b) - new Date(a))[0];

  const freshness = getFreshness(latestTimestamp);

  return (
    <>
      {error ? (
        <DataNotice>
          Unable to retrieve air-quality data. Check that your Python backend
          is running.
          <button className="secondary-button" onClick={onRefresh}>
            <RefreshCw size={15} /> Retry connection
          </button>
        </DataNotice>
      ) : (
        <DataNotice>
          {loading && !data
            ? "Connecting to the Visakhapatnam monitoring station..."
            : "Measurements retrieved from OpenAQ. Concentrations are not AQI values."}
        </DataNotice>
      )}

      <section className="hero">
        <div>
          <span className="eyebrow light">YOUR CITY AT A GLANCE</span>
          <h2>Make every outdoor<br />moment count.</h2>
          <p>
            Explore air-quality information and plan your outdoor
            activities with greater confidence.
          </p>
          <button onClick={() => onNavigate("locations")}>
            Explore monitoring stations <ArrowRight size={16} />
          </button>
        </div>
        <div className="hero-symbol">
          <Sun size={76} strokeWidth={1.2} />
        </div>
      </section>

      <section className="section">
        <SectionHeading
          title="Air quality snapshot"
          description="Measured pollutant concentrations · µg/m³"
          tag={data ? "OPENAQ DATA" : "AWAITING DATA"}
        />

        <div className="metric-grid">
          <Metric
            title="PM2.5"
            value={pm25?.value ?? "—"}
            unit={pm25?.unit || ""}
            description="Fine particulate matter"
            index={0}
          />
          <Metric
            title="PM10"
            value={pm10?.value ?? "—"}
            unit={pm10?.unit || ""}
            description="Coarse particulate matter"
            index={1}
          />
          <Metric
            title="Available measurements"
            value={data?.measurement_count ?? "—"}
            unit="records"
            description="Records returned by OpenAQ"
            index={2}
          />
          <Metric
            title="Data freshness"
            value={data ? freshness : "—"}
            unit=""
            description={
              latestTimestamp
                ? formatTimestamp(latestTimestamp)
                : "Waiting for timestamp"
            }
            index={3}
          />
        </div>

        <button
          className="secondary-button"
          onClick={onRefresh}
          disabled={loading}
        >
          <RefreshCw size={15} />
          {loading ? "Refreshing..." : "Refresh measurements"}
        </button>
      </section>

      {data && <PollutantIntelligence measurements={measurements} />}

      <section className="section">
        <SectionHeading
          title="Monitoring station"
          description="Verified monitoring location in Visakhapatnam."
          tag={data ? "1 VERIFIED LOCATION" : "AWAITING DATA"}
        />

        {data ? (
          <div className="station-list">
            <Station
              station={data.station}
              measurements={measurements}
            />
          </div>
        ) : (
          <p>
            {loading
              ? "Loading monitoring station..."
              : "Station information is currently unavailable."}
          </p>
        )}

        <button
          className="secondary-button"
          onClick={() => onNavigate("locations")}
        >
          View location details <ChevronRight size={16} />
        </button>
      </section>

      {data && (
        <section className="section">
          <SectionHeading
            title="Source information"
            description="Transparency about the data being displayed."
          />
          <div className="info-panel">
            <div className="panel-icon"><AlertCircle size={24} /></div>
            <div>
              <h3>Measurement details</h3>
              <p>
                Source: {data.source} · Station ID: {data.location_id}
                <br />
                Last retrieved: {formatTimestamp(data.retrieved_at)}
                <br />
                Measurement timestamp: {formatTimestamp(latestTimestamp)}
                <br />
                Data freshness: {freshness}
                <br />
                AQI calculation: Not implemented yet.
              </p>
            </div>
          </div>
        </section>
      )}

      <section className="section planner">
        <div>
          <span className="eyebrow">PLAN WITH AWARENESS</span>
          <h2>Your outdoor activity planner</h2>
          <p>
            Compare locations and time windows using measured data,
            forecasts and data-quality indicators.
          </p>
          <button
            className="secondary-button"
            onClick={() => onNavigate("planner")}
          >
            Explore planner <ArrowRight size={16} />
          </button>
        </div>
        <div className="planner-icon">
          <Sparkles size={34} />
        </div>
      </section>
    </>
  );
}

function LocationExplorer({ data, loading, error }) {
  const measurements = data?.measurements || [];

  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">VISAKHAPATNAM PILOT</span>
        <h2>Explore your surroundings.</h2>
        <p>
          View measurements from the verified Visakhapatnam monitoring station.
        </p>
      </div>

      {error && (
        <DataNotice>
          Station data is unavailable. Please check the backend connection.
        </DataNotice>
      )}

      <section className="section">
        <SectionHeading
          title="Monitoring locations"
          description="Currently connected OpenAQ monitoring location."
          tag={data ? "1 LOCATION" : "AWAITING DATA"}
        />

        {loading && !data && <p>Loading station information...</p>}

        {data && (
          <>
            <div className="station-list">
              <Station station={data.station} measurements={measurements} />
            </div>

            <div className="info-panel">
              <div className="panel-icon"><MapPin size={24} /></div>
              <div>
                <h3>Station coordinates</h3>
                <p>
                  Latitude: {data.coordinates?.latitude}
                  <br />
                  Longitude: {data.coordinates?.longitude}
                  <br />
                  OpenAQ location ID: {data.location_id}
                </p>
              </div>
            </div>
          </>
        )}
      </section>

      <section className="section info-panel">
        <div className="panel-icon"><Navigation size={24} /></div>
        <div>
          <h3>Location intelligence</h3>
          <p>
            Station distance, measurement freshness, missing readings and
            source reliability must be evaluated before associating this
            station's measurements with another selected location.
          </p>
        </div>
      </section>

      <section className="section info-panel">
        <div className="panel-icon"><Waves size={24} /></div>
        <div>
          <h3>Coastal environment</h3>
          <p>
            Coastal, central and industrial areas may experience different
            environmental conditions. This station should not automatically
            be treated as representative of every location in the city.
          </p>
        </div>
      </section>
    </>
  );
}

function ActivityPlanner() {
  const [activity, setActivity] = useState("Walking");
  const [time, setTime] = useState("Morning");

  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">OUTDOOR PLANNING</span>
        <h2>Make time for the outdoors.</h2>
        <p>
          Choose an activity and a preferred time window to preview the
          planning experience.
        </p>
      </div>

      <DataNotice>
        Preview mode. Live AQI recommendations are not available yet.
      </DataNotice>

      <section className="section planner-form">
        <h3><Activity size={19} /> Choose your activity</h3>
        <div className="choice-grid">
          {["Walking", "Running", "Cycling", "Outdoor sports"].map((item) => (
            <button
              key={item}
              className={`choice-card ${activity === item ? "selected" : ""}`}
              onClick={() => setActivity(item)}
            >
              {item}
            </button>
          ))}
        </div>

        <h3><CalendarDays size={19} /> Preferred time window</h3>
        <div className="choice-grid">
          {["Morning", "Afternoon", "Evening"].map((item) => (
            <button
              key={item}
              className={`choice-card ${time === item ? "selected" : ""}`}
              onClick={() => setTime(item)}
            >
              {item}
            </button>
          ))}
        </div>

        <div className="planner-result">
          <span className="eyebrow">YOUR SELECTION</span>
          <h3>{activity} · {time}</h3>
          <p>
            Your preference is saved for this preview. A reliable
            recommendation requires AQI calculation, forecast data,
            measurement freshness and uncertainty checks.
          </p>
        </div>
      </section>
    </>
  );
}

function AirQualityHistory() {
  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">ENVIRONMENTAL TRENDS</span>
        <h2>Understand the bigger picture.</h2>
        <p>
          Explore historical air-quality measurements once data collection
          is connected.
        </p>
      </div>

      <DataNotice>
        Historical measurements are not connected yet. No trend is being inferred.
      </DataNotice>

      <div className="metric-grid history-metrics">
        <Metric title="Historical records" value="—" unit="pending" description="Awaiting data ingestion" index={0} />
        <Metric title="Daily averages" value="—" unit="pending" description="Awaiting measurements" index={1} />
        <Metric title="Trend analysis" value="—" unit="pending" description="Awaiting time series" index={2} />
        <Metric title="Source coverage" value="1" unit="station" description="Currently verified location" index={3} />
      </div>

      <section className="section info-panel">
        <div className="panel-icon">
          <ChartNoAxesCombined size={24} />
        </div>
        <div>
          <h3>Historical intelligence</h3>
          <p>
            The history module will show dated pollutant measurements,
            station coverage, missing-data indicators and changes over time.
            Historical observations will remain distinct from forecasts.
          </p>
        </div>
      </section>
    </>
  );
}

function App() {
  const [showFog, setShowFog] = useState(true);
  const [activePage, setActivePage] = useState("overview");
  const [direction, setDirection] = useState(1);
  const [greeting, setGreeting] = useState(getGreeting);

  const [airData, setAirData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchAirQuality = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(API_URL);

      if (!response.ok) {
        throw new Error(`Backend returned HTTP ${response.status}`);
      }

      const result = await response.json();

      if (!Array.isArray(result.measurements)) {
        throw new Error("Unexpected air-quality data format.");
      }

      setAirData(result);
    } catch (err) {
      console.error("Air-quality fetch failed:", err);
      setError(err.message || "Unable to connect to the backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => setShowFog(false), 5200);

    const updateGreeting = () => setGreeting(getGreeting());

    updateGreeting();

    const interval = setInterval(updateGreeting, 60000);
    document.addEventListener("visibilitychange", updateGreeting);

    fetchAirQuality();

    return () => {
      clearTimeout(timer);
      clearInterval(interval);
      document.removeEventListener("visibilitychange", updateGreeting);
    };
  }, [fetchAirQuality]);

  const navigate = (page) => {
    const currentIndex = navigation.findIndex(
      (item) => item.id === activePage
    );
    const nextIndex = navigation.findIndex(
      (item) => item.id === page
    );

    if (page === activePage || nextIndex === -1) return;

    setDirection(nextIndex > currentIndex ? 1 : -1);
    setActivePage(page);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const page = navigation.find((item) => item.id === activePage);

  return (
    <div className="app">
      {showFog && (
        <div className="fog-reveal" aria-hidden="true">
          <div className="fog-centre-light" />
          <div className="fog-layer fog-layer-one" />
          <div className="fog-layer fog-layer-two" />
          <div className="fog-layer fog-layer-three" />
          <div className="fog-corner fog-top-left" />
          <div className="fog-corner fog-top-right" />
          <div className="fog-corner fog-bottom-left" />
          <div className="fog-corner fog-bottom-right" />
        </div>
      )}

      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon"><Wind size={22} /></span>
          <div>Clear Air<span>WINDOW</span></div>
        </div>

        <p className="nav-label">WORKSPACE</p>

        {navigation.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`nav-item ${activePage === id ? "active" : ""}`}
            onClick={() => navigate(id)}
          >
            <Icon size={17} />
            {label}
          </button>
        ))}

        <div className="sidebar-bottom">
          <span className="status-dot"></span>
          Environmental Intelligence
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <span className="eyebrow">AIR QUALITY INTELLIGENCE</span>
            <h1>
              {activePage === "overview" ? greeting : page.label}
            </h1>
            <p>Understand your environment before heading outdoors.</p>
          </div>

          <div className="location-pill">
            <MapPin size={16} /> Visakhapatnam, India
          </div>
        </header>

        <AnimatePresence mode="wait" custom={direction}>
          <motion.div
            key={activePage}
            custom={direction}
            variants={pageVariants}
            initial="initial"
            animate="animate"
            exit="exit"
          >
            {activePage === "overview" && (
              <Overview
                data={airData}
                loading={loading}
                error={error}
                onNavigate={navigate}
                onRefresh={fetchAirQuality}
              />
            )}

            {activePage === "locations" && (
              <LocationExplorer
                data={airData}
                loading={loading}
                error={error}
              />
            )}

            {activePage === "planner" && <ActivityPlanner />}
            {activePage === "history" && <AirQualityHistory />}
          </motion.div>
        </AnimatePresence>

        <footer>
          Clear Air Window · Visakhapatnam Pilot · Built on AWS
        </footer>
      </main>
    </div>
  );
}

export default App;
