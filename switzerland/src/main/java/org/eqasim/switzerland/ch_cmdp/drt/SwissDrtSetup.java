package org.eqasim.switzerland.ch_cmdp.drt;

import java.util.Map;

import org.eqasim.core.components.config.EqasimConfigGroup;
import org.eqasim.core.simulation.mode_choice.EqasimModeChoiceModule;
import org.eqasim.core.simulation.modes.drt.analysis.DrtAnalysisModule;
import org.eqasim.core.simulation.modes.drt.utils.AdaptConfigForDrt;
import org.matsim.contrib.drt.run.MultiModeDrtConfigGroup;
import org.matsim.contrib.dvrp.run.DvrpQSimComponents;
import org.matsim.core.config.CommandLine;
import org.matsim.core.config.Config;
import org.matsim.core.controler.Controler;
import org.matsim.core.mobsim.qsim.components.QSimComponentsConfig;
import org.matsim.core.utils.misc.Time;

/**
 * Optional, single-mode DRT starter for the Swiss CMDP runner; requires QSim.
 * Enable with {@code --drt-vehicles drt_vehicles.xml}; the path is relative to the input config.
 * Without this option, an existing DRT config is used as supplied and a non-DRT run is unchanged.
 *
 * <p>Create the fleet with {@code org.eqasim.core.simulation.modes.drt.utils.CreateDrtVehicles}:
 * {@code --network-path network.xml.gz --output-vehicles-path drt_vehicles.xml
 * --vehicles-number 100 --vehicles-capacity 4 --service-begin-time 0 --service-end-time 108000}.
 * Vehicle counts/capacities and operating hours are experiment inputs, not calibrated defaults.
 * Start links must belong to the simulation's car network; scale fleet size to the demand sample.
 *
 * <p>The core adapter supplies door-to-door operation, 15 s stops, 600 s maximum wait,
 * travel-time constraints with alpha=1.5 and beta=300 s, extensive insertion search, and
 * plus-one rebalancing every 1800 s on a 500 m grid. Edit the generated {@code run_config.xml}
 * (keeping its input paths valid) for subsequent runs without {@code --drt-vehicles}.
 * That XML exposes fleet, optimizer, rebalancing and service settings without adding CLI flags.
 * Set {@code eqasim.analysisInterval} to a positive iteration interval to also write the core
 * DRT passenger/vehicle CSVs; its driver filter keeps DRT vehicles out of passenger statistics.
 * For service-area operation also enable the core {@code DrtServiceAreaConstraint}; merely
 * limiting fleet start locations does not restrict the area passengers may travel in.
 *
 * <p>Still to supply for a behavioural experiment:
 * <ul>
 * <li>Calibrate {@code drt.alpha_u}, {@code drt.betaTravelTime_u_min},
 * {@code drt.betaWaitingTime_u_min} and {@code drt.betaAccessEgressTime_u_min} using the existing
 * {@code --mode-parameter:NAME VALUE} options or mode-parameter YAML. They default to zero;
 * this starter deliberately does not invent Swiss DRT coefficients.</li>
 * <li>Implement/bind a fare {@code CostModel} and select it in the eqasim DRT cost-model mapping
 * if service is priced. The starter uses {@code ZeroCostModel} (free rides). MATSim fare events
 * alone do not supply the cost used by eqasim's choice estimator.</li>
 * <li>If needed, replace {@code DrtPredictor}: the core predictor uses configured worst-case
 * travel/wait times, not experienced fleet waiting times. No custom rejection-learning policy
 * or Swiss-specific DRT utility interactions are implemented here.</li>
 * </ul>
 */
public final class SwissDrtSetup {
    public static final String VEHICLES_OPTION = "drt-vehicles";

    private SwissDrtSetup() { }

    /** Call after updateConfig, before command-line config overrides and scenario loading. */
    public static void applyCommand(CommandLine command, Config config) throws CommandLine.ConfigurationException {
        if (!command.hasOption(VEHICLES_OPTION)) return;
        String fleet = command.getOptionStrict(VEHICLES_OPTION);
        if (fleet.isBlank()) {
            throw new CommandLine.ConfigurationException("--drt-vehicles requires a fleet file");
        }
        if (config.getModules().get(MultiModeDrtConfigGroup.GROUP_NAME) instanceof MultiModeDrtConfigGroup drt
                && !drt.getModalElements().isEmpty()) {
            throw new CommandLine.ConfigurationException(
                    "DRT is already configured in XML; edit its vehiclesFile and omit --drt-vehicles");
        }

        // Preserve a configured end time; otherwise allow trips through 30:00.
        // The adapter fixes QSim's start at 0 and derives a leg-time constraint from the fleet's
        // earliest start/latest end. This is an availability window, not a capacity guarantee.
        String endTime = config.qsim().getEndTime().isDefined()
                ? Time.writeTime(config.qsim().getEndTime().seconds()) : "30:00:00";
        AdaptConfigForDrt.adapt(config,
                Map.of("drt", fleet),
                Map.of("drt", "door2door"),
                Map.of("drt", EqasimModeChoiceModule.DRT_ESTIMATOR_NAME),
                Map.of("drt", EqasimModeChoiceModule.ZERO_COST_MODEL_NAME),
                Map.of("drt", "true"),
                endTime,
                null); // Keep SwissDetailedModeAvailability, including its freight restrictions.
    }

    /** Reuse fleet/passenger analysis and exclude synthetic DRT drivers from passenger statistics. */
    public static void configureController(Controler controller) {
        if (controller.getConfig().getModules().get(MultiModeDrtConfigGroup.GROUP_NAME)
                instanceof MultiModeDrtConfigGroup drt && !drt.getModalElements().isEmpty()
                && EqasimConfigGroup.get(controller.getConfig()).getAnalysisInterval() > 0) {
            // The DRT shutdown writer requires CSVs from an active analysis iteration,
            // so do not install it when analysis is disabled.
            controller.addOverridingModule(new DrtAnalysisModule());
        }
    }

    /** Reapply DRT in the runner's final component selection, alongside SBB transit. */
    public static void configureQSim(Config config, QSimComponentsConfig components) {
        if (config.getModules().get(MultiModeDrtConfigGroup.GROUP_NAME) instanceof MultiModeDrtConfigGroup drt
                && !drt.getModalElements().isEmpty()) {
            DvrpQSimComponents.activateAllModes(drt).configure(components);
        }
    }
}
