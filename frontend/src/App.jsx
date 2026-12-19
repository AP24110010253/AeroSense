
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
  Footprints,
  Trophy,
  HeartPulse,
  ShieldCheck,
} from "lucide-react";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000";
const API_URL = `${API_BASE}/api/air-quality`;
const RECOMMENDATIONS_URL = `${API_BASE}/api/recommendations`;
const AQI_URL = `${API_BASE}/api/aqi`;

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
    (item) =>
      item.parameter?.toLowerCase() === parameter.toLowerCase()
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
        <span>OpenAQ monitoring station · Multi-city network</span>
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

// --------------------------------------------------
// AQI SNAPSHOT
// --------------------------------------------------

function AQISnapshot({ recommendations }) {
  const result = recommendations?.recommendations;

  if (!result || result.status !== "Generated") return null;

  return (
    <section className="section">
      <SectionHeading
        title="Environmental intelligence"
        description="Rolling AQI and pollutant-based insights."
        tag="LIVE AQI"
      />

      <div className="info-panel">
        <div className="panel-icon">
          <Wind size={25} />
        </div>

        <div>
          <h3>
            AQI {result.aqi} · {result.category}
          </h3>
          <p>
            Dominant pollutant: {result.dominant_pollutant}
            <br />
            Data freshness: {result.data_freshness?.status}
            <br />
            {result.activities?.walking?.reason}
          </p>
        </div>
      </div>
    </section>
  );
}

// --------------------------------------------------
// OVERVIEW PAGE
// --------------------------------------------------

function Overview({
  data,
  recommendations,
  loading,
  error,
  onNavigate,
  onRefresh,
}) {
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
            ? "Connecting to the selected monitoring station..."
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

      {recommendations && (
        <AQISnapshot recommendations={recommendations} />
      )}

      {data && <PollutantIntelligence measurements={measurements} />}

      <section className="section">
        <SectionHeading
          title="Monitoring station"
          description={`Monitoring location in ${data?.city || "the selected city"}.`}
          tag={data ? "SELECTED LOCATION" : "AWAITING DATA"}
        />

        {data ? (
          <div className="station-list">
            <Station station={data.station} measurements={measurements} />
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
            <div className="panel-icon">
              <AlertCircle size={24} />
            </div>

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
                AQI calculation: Available through the AQI API.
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
            Get activity recommendations based on live air-quality
            measurements and pollutant intelligence.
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

// --------------------------------------------------
// DATA RELIABILITY PANEL
// --------------------------------------------------

function DataReliabilityPanel({ aqiData, loading, error }) {
  const details = aqiData?.pollutant_details || {};
  const entries = Object.entries(details);
  const usable = entries.filter(([, item]) => item?.average !== null && item?.average !== undefined);
  const totalValidHours = usable.reduce((sum, [, item]) => sum + (item.valid_hours || 0), 0);
  const totalRequiredHours = usable.reduce((sum, [, item]) => sum + (item.required_hours || 0), 0);
  const coverage = totalRequiredHours
    ? Math.round((totalValidHours / totalRequiredHours) * 100)
    : null;

  return (
    <section className="section">
      <SectionHeading
        title="Data reliability"
        description="Coverage and completeness of the pollutant averages used by AeroSense."
        tag={loading ? "CHECKING" : usable.length ? "LIVE AUDIT" : "UNAVAILABLE"}
      />

      {loading ? (
        <DataNotice>Checking pollutant coverage and valid-hour counts...</DataNotice>
      ) : error ? (
        <DataNotice>Reliability details could not be loaded. {error}</DataNotice>
      ) : (
        <>
          <div className="metric-grid">
            <Metric
              title="Usable pollutants"
              value={usable.length}
              unit={`/ ${entries.length || 0}`}
              description="Pollutants with a calculated rolling average"
              index={0}
            />
            <Metric
              title="Valid-hour coverage"
              value={coverage === null ? "—" : coverage}
              unit={coverage === null ? "" : "%"}
              description="Valid hours compared with configured minimums"
              index={1}
            />
            <Metric
              title="Unavailable pollutants"
              value={aqiData?.unavailable_pollutants?.length ?? "—"}
              unit=""
              description="Not available for this station or time window"
              index={2}
            />
            <Metric
              title="Station count"
              value="20"
              unit="registered"
              description="Stations across five registered cities"
              index={3}
            />
          </div>

          <div className="info-panel">
            <div className="panel-icon"><ShieldCheck size={24} /></div>
            <div>
              <h3>How to read this audit</h3>
              <p>
                Valid-hour coverage is an engineering data-completeness indicator,
                not a certification of sensor accuracy or official AQI compliance.
                AeroSense now supports a registered multi-city station network. Each reading represents only the selected monitoring station and should not be assumed to represent the entire city.
              </p>
            </div>
          </div>

          <div className="metric-grid" style={{ marginTop: "18px" }}>
            {entries.map(([pollutant, item], index) => (
              <Metric
                key={pollutant}
                title={pollutant}
                value={item.valid_hours ?? "—"}
                unit={` / ${item.window_hours ?? "—"} h`}
                description={`${item.status || "Status unavailable"} · ${item.required_hours ?? "—"} valid hours required`}
                index={index}
              />
            ))}
          </div>
          {aqiData?.methodology_note && (
            <p className="data-method-note">{aqiData.methodology_note}</p>
          )}
        </>
      )}
    </section>
  );
}

// --------------------------------------------------
// LOCATION EXPLORER
// --------------------------------------------------

function LocationExplorer({ data, loading, error, aqiData, aqiLoading, aqiError }) {
  const measurements = data?.measurements || [];

  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">MULTI-CITY MONITORING</span>
        <h2>Explore your surroundings.</h2>
        <p>
          View measurements from the selected OpenAQ monitoring station.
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
              <div className="panel-icon">
                <MapPin size={24} />
              </div>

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
        <div className="panel-icon">
          <Navigation size={24} />
        </div>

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
        <div className="panel-icon">
          <Waves size={24} />
        </div>

        <div>
          <h3>Coastal environment</h3>
          <p>
            Coastal, central and industrial areas may experience different
            environmental conditions. This station should not automatically
            be treated as representative of every location in the city.
          </p>
        </div>
      </section>

      <DataReliabilityPanel
        aqiData={aqiData}
        loading={aqiLoading}
        error={aqiError}
      />
    </>
  );
}

// --------------------------------------------------
// ACTIVITY RECOMMENDATION CARD
// --------------------------------------------------

function RecommendationCard({
  activity,
  icon: Icon,
  recommendation,
}) {
  const general = recommendation?.general_population;
  const sensitive = recommendation?.sensitive_groups;

  if (!recommendation) return null;

  return (
    <motion.div
      className="metric-card"
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      style={{
        minHeight: "unset",
        padding: "22px",
        display: "flex",
        flexDirection: "column",
        gap: "12px",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
        <div className="panel-icon">
          <Icon size={23} />
        </div>

        <div>
          <strong>{activity}</strong>
          <p style={{ margin: 0, fontSize: "12px" }}>
            {recommendation.intensity}
          </p>
        </div>
      </div>

      <div>
        <span className="eyebrow">GENERAL POPULATION</span>
        <h3 style={{ marginTop: "8px" }}>
          {general?.decision || "Unavailable"}
        </h3>
        <p>{general?.advice}</p>
      </div>

      <div style={{ borderTop: "1px solid rgba(120,120,120,0.2)", paddingTop: "12px" }}>
        <span className="eyebrow">SENSITIVE GROUPS</span>
        <p style={{ marginTop: "8px" }}>
          {sensitive?.advice || "No recommendation available."}
        </p>
      </div>

      <div style={{ borderTop: "1px solid rgba(120,120,120,0.2)", paddingTop: "12px" }}>
        <span className="eyebrow">WHY THIS RECOMMENDATION?</span>
        <p>{recommendation.reason}</p>
      </div>
    </motion.div>
  );
}

// --------------------------------------------------
// ACTIVITY PLANNER
// --------------------------------------------------

function ActivityPlanner({
  recommendations,
  loading,
  error,
  onRefresh,
}) {
  const [activity, setActivity] = useState("walking");
  const [population, setPopulation] = useState("general_population");

  const result = recommendations?.recommendations;
  const activities = result?.activities || {};

  const selectedRecommendation = activities[activity];

  const activityOptions = [
    { id: "walking", label: "Walking", icon: Footprints },
    { id: "running", label: "Running", icon: Activity },
    { id: "cricket", label: "Outdoor Cricket", icon: Trophy },
  ];

  return (
    <>
      <div className="page-intro">
        <span className="eyebrow">OUTDOOR PLANNING</span>
        <h2>Make smarter outdoor decisions.</h2>
        <p>
          Recommendations generated using live pollutant averages
          and the AeroSense activity intelligence engine.
        </p>
      </div>

      {loading ? (
        <DataNotice>
          <RefreshCw size={15} /> Retrieving live activity recommendations...
        </DataNotice>
      ) : error ? (
        <DataNotice>
          Unable to retrieve recommendations. Check your backend connection.
          <button className="secondary-button" onClick={onRefresh}>
            <RefreshCw size={15} /> Retry
          </button>
        </DataNotice>
      ) : result?.status === "Generated" ? (
        <DataNotice>
          Live recommendations generated from OpenAQ hourly measurements.
        </DataNotice>
      ) : (
        <DataNotice>
          Recommendations are currently unavailable because the AQI
          or data freshness requirements were not satisfied.
        </DataNotice>
      )}

      {result?.status === "Generated" && (
        <>
          <section className="section">
            <SectionHeading
              title="Current environmental conditions"
              description="Latest AQI calculation used for recommendations."
              tag="LIVE"
            />

            <div className="metric-grid">
              <Metric
                title="Overall AQI"
                value={result.aqi}
                unit=""
                description={result.category}
                index={0}
              />

              <Metric
                title="Dominant pollutant"
                value={result.dominant_pollutant}
                unit=""
                description="Highest pollutant sub-index"
                index={1}
              />

              <Metric
                title="Data freshness"
                value={result.data_freshness?.status}
                unit=""
                description={`${result.data_freshness?.age_hours ?? "—"} hours since calculation`}
                index={2}
              />

              <Metric
                title="Recommendation engine"
                value="Active"
                unit=""
                description="Rule-based decision support"
                index={3}
              />
            </div>
          </section>

          <section className="section planner-form">
            <SectionHeading
              title="Choose your activity"
              description="Select an activity to see its current recommendation."
            />

            <div className="choice-grid">
              {activityOptions.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  className={`choice-card ${activity === id ? "selected" : ""}`}
                  onClick={() => setActivity(id)}
                >
                  <Icon size={19} />
                  {label}
                </button>
              ))}
            </div>

            <h3>
              <HeartPulse size={19} /> Recommendation for
            </h3>

            <div className="choice-grid">
              <button
                className={`choice-card ${population === "general_population" ? "selected" : ""}`}
                onClick={() => setPopulation("general_population")}
              >
                General population
              </button>

              <button
                className={`choice-card ${population === "sensitive_groups" ? "selected" : ""}`}
                onClick={() => setPopulation("sensitive_groups")}
              >
                Sensitive groups
              </button>
            </div>

            {selectedRecommendation && (
              <div className="planner-result">
                <span className="eyebrow">CURRENT RECOMMENDATION</span>

                <h3>{selectedRecommendation.name}</h3>

                <h2>
                  {selectedRecommendation[population]?.decision}
                </h2>

                <p>
                  {selectedRecommendation[population]?.advice}
                </p>

                <div className="info-panel" style={{ marginTop: "18px" }}>
                  <div className="panel-icon">
                    <ShieldCheck size={23} />
                  </div>

                  <div>
                    <h3>Why this recommendation?</h3>
                    <p>{selectedRecommendation.reason}</p>
                  </div>
                </div>
              </div>
            )}
          </section>

          <section className="section">
            <SectionHeading
              title="Activity comparison"
              description="Compare the current guidance for each outdoor activity."
            />

            <div className="metric-grid">
              <RecommendationCard
                activity="Walking"
                icon={Footprints}
                recommendation={activities.walking}
              />

              <RecommendationCard
                activity="Running"
                icon={Activity}
                recommendation={activities.running}
              />

              <RecommendationCard
                activity="Outdoor Cricket"
                icon={Trophy}
                recommendation={activities.cricket}
              />
            </div>
          </section>

          <section className="section info-panel">
            <div className="panel-icon">
              <AlertCircle size={24} />
            </div>

            <div>
              <h3>Important health information</h3>
              <p>{result.disclaimer}</p>
              <p>
                AQI eligibility thresholds and health guidance require
                further validation against official CPCB and health
                authority guidance. This feature does not predict
                future air quality.
              </p>
            </div>
          </section>
        </>
      )}

      {!loading && !result?.activities && (
        <section className="section">
          <button
            className="secondary-button"
            onClick={onRefresh}
          >
            <RefreshCw size={15} /> Refresh recommendations
          </button>
        </section>
      )}
    </>
  );
}

// --------------------------------------------------
// AIR QUALITY HISTORY
// --------------------------------------------------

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
        <Metric
          title="Historical records"
          value="—"
          unit="pending"
          description="Awaiting data ingestion"
          index={0}
        />

        <Metric
          title="Daily averages"
          value="—"
          unit="pending"
          description="Awaiting measurements"
          index={1}
        />

        <Metric
          title="Trend analysis"
          value="—"
          unit="pending"
          description="Awaiting time series"
          index={2}
        />

        <Metric
          title="Source coverage"
          value="1"
          unit="station"
          description="Currently verified location"
          index={3}
        />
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

// --------------------------------------------------
// MAIN APPLICATION
// --------------------------------------------------

function App() {
  const [showFog, setShowFog] = useState(true);
  const [activePage, setActivePage] = useState("overview");
  const [direction, setDirection] = useState(1);
  const [greeting, setGreeting] = useState(getGreeting);
  const [stationList, setStationList] = useState([]);
  const [selectedCity, setSelectedCity] = useState("Visakhapatnam");
  const [selectedStationId, setSelectedStationId] = useState(5628);

  const [airData, setAirData] = useState(null);
  const [recommendationData, setRecommendationData] = useState(null);
  const [aqiData, setAqiData] = useState(null);

  const [loading, setLoading] = useState(true);
  const [recommendationsLoading, setRecommendationsLoading] = useState(true);
  const [aqiLoading, setAqiLoading] = useState(true);

  const [error, setError] = useState("");
  const [recommendationError, setRecommendationError] = useState("");
  const [aqiError, setAqiError] = useState("");

  // Load the approved multi-city station registry once.
  useEffect(() => {
    fetch(`${API_BASE}/api/stations`)
      .then((response) => {
        if (!response.ok) throw new Error(`Station registry returned HTTP ${response.status}`);
        return response.json();
      })
      .then((result) => setStationList(result.stations || []))
      .catch((err) => console.error("Station registry load failed:", err));
  }, []);

  const cities = [...new Set(stationList.map((station) => station.city))].sort();
  const stationsForCity = stationList.filter((station) => station.city === selectedCity);
  const selectedStation = stationList.find((station) => station.location_id === Number(selectedStationId));

  const handleCityChange = (city) => {
    setSelectedCity(city);
    const firstStation = stationList.find((station) => station.city === city);
    if (firstStation) setSelectedStationId(firstStation.location_id);
  };

  // Fetch existing live measurements.
  const fetchAirQuality = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}?location_id=${selectedStationId}`);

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
  }, [selectedStationId]);

  // Fetch the new live recommendation endpoint.
  const fetchRecommendations = useCallback(async () => {
    setRecommendationsLoading(true);
    setRecommendationError("");

    try {
      const response = await fetch(`${RECOMMENDATIONS_URL}?location_id=${selectedStationId}`);

      if (!response.ok) {
        throw new Error(
          `Recommendation API returned HTTP ${response.status}`
        );
      }

      const result = await response.json();

      setRecommendationData(result);
    } catch (err) {
      console.error("Recommendation fetch failed:", err);
      setRecommendationError(
        err.message || "Unable to retrieve recommendations."
      );
    } finally {
      setRecommendationsLoading(false);
    }
  }, [selectedStationId]);

  // Fetch AQI calculation details for the station reliability audit.
  const fetchAqiDetails = useCallback(async () => {
    setAqiLoading(true);
    setAqiError("");

    try {
      const response = await fetch(`${AQI_URL}?location_id=${selectedStationId}`);
      if (!response.ok) {
        throw new Error(`AQI API returned HTTP ${response.status}`);
      }

      const result = await response.json();
      setAqiData(result);
    } catch (err) {
      console.error("AQI details fetch failed:", err);
      setAqiError(err.message || "Unable to retrieve AQI details.");
    } finally {
      setAqiLoading(false);
    }
  }, [selectedStationId]);

  const refreshAll = useCallback(() => {
    fetchAirQuality();
    fetchRecommendations();
    fetchAqiDetails();
  }, [fetchAirQuality, fetchRecommendations, fetchAqiDetails]);

  useEffect(() => {
    const timer = setTimeout(() => setShowFog(false), 5200);

    const updateGreeting = () => setGreeting(getGreeting());

    updateGreeting();

    const interval = setInterval(updateGreeting, 60000);

    document.addEventListener("visibilitychange", updateGreeting);

    refreshAll();

    return () => {
      clearTimeout(timer);
      clearInterval(interval);
      document.removeEventListener("visibilitychange", updateGreeting);
    };
  }, [refreshAll]);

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
          <span className="brand-icon">
            <Wind size={22} />
          </span>
          <div>
            AeroSense<span>INTELLIGENCE</span>
          </div>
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
            <span className="eyebrow">LOCATION-AWARE ENVIRONMENTAL INTELLIGENCE</span>

            <h1>
              {activePage === "overview" ? greeting : page.label}
            </h1>

            <p>Understand your environment before heading outdoors.</p>
          </div>

          <div className="location-pill" style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap" }}>
            <MapPin size={16} />
            <select aria-label="Select city" value={selectedCity} onChange={(event) => handleCityChange(event.target.value)} style={{ border: "0", background: "transparent", color: "inherit", font: "inherit", maxWidth: "145px" }}>
              {cities.map((city) => <option key={city} value={city}>{city}</option>)}
            </select>
            <select aria-label="Select monitoring station" value={selectedStationId} onChange={(event) => setSelectedStationId(Number(event.target.value))} style={{ border: "0", background: "transparent", color: "inherit", font: "inherit", maxWidth: "210px" }}>
              {stationsForCity.map((station) => <option key={station.location_id} value={station.location_id}>{station.name}</option>)}
            </select>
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
                recommendations={recommendationData}
                loading={loading}
                error={error}
                onNavigate={navigate}
                onRefresh={refreshAll}
              />
            )}

            {activePage === "locations" && (
              <LocationExplorer
                data={airData}
                loading={loading}
                error={error}
                aqiData={aqiData}
                aqiLoading={aqiLoading}
                aqiError={aqiError}
              />
            )}

            {activePage === "planner" && (
              <ActivityPlanner
                recommendations={recommendationData}
                loading={recommendationsLoading}
                error={recommendationError}
                onRefresh={fetchRecommendations}
              />
            )}

            {activePage === "history" && <AirQualityHistory />}
          </motion.div>
        </AnimatePresence>

        <footer>
          AeroSense · Multi-city Environmental Intelligence · OpenAQ Data
        </footer>
      </main>
    </div>
  );
}

export default App;
