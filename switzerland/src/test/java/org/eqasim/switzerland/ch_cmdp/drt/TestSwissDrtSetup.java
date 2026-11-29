package org.eqasim.switzerland.ch_cmdp.drt;

import java.nio.file.Files;
import java.util.List;
import java.util.Set;

import ch.sbb.matsim.mobsim.qsim.pt.SBBTransitEngineQSimModule;
import org.eqasim.core.components.config.EqasimConfigGroup;
import org.eqasim.core.simulation.mode_choice.EqasimModeChoiceModule;
import org.eqasim.core.simulation.mode_choice.constraints.leg_time.LegTimeConstraintConfigGroup;
import org.eqasim.core.simulation.mode_choice.constraints.leg_time.LegTimeConstraintSingleLegConfigGroup;
import org.eqasim.switzerland.ch_cmdp.SwitzerlandConfigurator;
import org.eqasim.switzerland.ch_cmdp.dsim.DsimIntegration2026;
import org.eqasim.switzerland.ch_cmdp.mode_choice.SwissModeChoiceModule;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.mode_availability.SwissDetailedModeAvailability;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;
import org.matsim.api.core.v01.Id;
import org.matsim.contrib.drt.run.DrtConfigGroup;
import org.matsim.contrib.drt.run.MultiModeDrtConfigGroup;
import org.matsim.contrib.dvrp.run.DvrpConfigGroup;
import org.matsim.contrib.dvrp.run.DvrpModes;
import org.matsim.contribs.discrete_mode_choice.modules.config.DiscreteModeChoiceConfigGroup;
import org.matsim.core.config.CommandLine;
import org.matsim.core.config.Config;
import org.matsim.core.config.ConfigUtils;
import org.matsim.core.mobsim.qsim.components.QSimComponentsConfig;
import org.matsim.core.mobsim.qsim.components.StandardQSimComponentConfigurator;
import org.matsim.core.population.PopulationUtils;

import static org.junit.Assert.*;

public class TestSwissDrtSetup {
    @Rule public TemporaryFolder temporary = new TemporaryFolder();

    @Test public void optInResolvesRelativeFleetAndSurvivesConfigReload() throws Exception {
        var config = config();
        config.qsim().setEndTime(90000);
        SwissDrtSetup.applyCommand(command("--drt-vehicles", "fleet.xml"), config);
        assertEquals(90000, config.qsim().getEndTime().seconds(), 0);
        assertTrue(config.getModules().containsKey(DvrpConfigGroup.GROUP_NAME));
        var dmc = DiscreteModeChoiceConfigGroup.getOrCreate(config);
        assertEquals(SwissModeChoiceModule.MODE_AVAILABILITY_NAME, dmc.getModeAvailability());
        assertTrue(dmc.getCachedModes().containsAll(Set.of("car", "drt")));
        assertTrue(dmc.getTripConstraints().contains(EqasimModeChoiceModule.DRT_WALK_CONSTRAINT));
        var constraint = LegTimeConstraintConfigGroup.getOrCreate(config)
                .getSingleLegParameterSetByMainModeByLegMode().get("drt").get("drt");
        var hours = (LegTimeConstraintSingleLegConfigGroup.TimeSlotConfigGroup) constraint
                .getParameterSets(LegTimeConstraintSingleLegConfigGroup.TimeSlotConfigGroup.GROUP_NAME).iterator().next();
        assertEquals(3600, hours.beginTime, 0);
        assertEquals(86400, hours.endTime, 0);

        // User config overrides must win over starter defaults.
        command("--config:qsim.endTime", "26:00:00").applyConfiguration(config);
        var output = temporary.getRoot().toPath().resolve("configured.xml");
        ConfigUtils.writeConfig(config, output.toString());
        var reloaded = ConfigUtils.loadConfig(output.toString());
        new SwitzerlandConfigurator(command()).updateConfig(reloaded);
        SwissDrtSetup.applyCommand(command(), reloaded);
        assertEquals(93600, reloaded.qsim().getEndTime().seconds(), 0);
        assertEquals("fleet.xml", DrtConfigGroup.getSingleModeDrtConfig(reloaded).getVehiclesFile());
        assertEquals(EqasimModeChoiceModule.DRT_ESTIMATOR_NAME, EqasimConfigGroup.get(reloaded).getEstimators().get("drt"));
        assertEquals(EqasimModeChoiceModule.ZERO_COST_MODEL_NAME, EqasimConfigGroup.get(reloaded).getCostModels().get("drt"));
        assertThrows(CommandLine.ConfigurationException.class,
                () -> SwissDrtSetup.applyCommand(command("--drt-vehicles", "fleet.xml"), reloaded));
        assertThrows(IllegalArgumentException.class, () -> new DsimIntegration2026().adaptConfig(reloaded));
    }

    @Test public void noOptInPreservesModesAndQSim() throws Exception {
        var config = config();
        var endTime = config.qsim().getEndTime();
        SwissDrtSetup.applyCommand(command(), config);
        assertEquals(endTime, config.qsim().getEndTime());
        assertFalse(config.getModules().containsKey(MultiModeDrtConfigGroup.GROUP_NAME));
        assertFalse(config.getModules().containsKey(DvrpConfigGroup.GROUP_NAME));
        var components = new QSimComponentsConfig();
        new StandardQSimComponentConfigurator(config).configure(components);
        var before = List.copyOf(components.getActiveComponents());
        SwissDrtSetup.configureQSim(config, components);
        assertEquals(before, components.getActiveComponents());
    }

    @Test public void configuredDrtModesArePassengerOnly() throws Exception {
        var config = config();
        var person = PopulationUtils.getFactory().createPerson(Id.createPersonId("passenger"));
        person.getAttributes().putAttribute("carAvail", "never");
        person.getAttributes().putAttribute("hasLicense", "no");
        person.getAttributes().putAttribute("bikeAvail", "never");
        var baseline = new SwissDetailedModeAvailability(config).getAvailableModes(person, List.of());
        var drt = new MultiModeDrtConfigGroup();
        var mode = new DrtConfigGroup();
        mode.setMode("local_drt");
        drt.addParameterSet(mode);
        config.addModule(drt);
        var availability = new SwissDetailedModeAvailability(config);
        var modes = availability.getAvailableModes(person, List.of());
        assertTrue(modes.remove("local_drt"));
        assertEquals(baseline, modes);
        person.getAttributes().putAttribute("isFreight", true);
        assertEquals(Set.of("truck"), availability.getAvailableModes(person, List.of()));
    }

    @Test public void finalSelectionKeepsDrtAndSbbTransitActiveTogether() throws Exception {
        var config = config();
        config.transit().setUseTransit(true);
        SwissDrtSetup.applyCommand(command("--drt-vehicles", "fleet.xml"), config);
        var components = new QSimComponentsConfig();
        new StandardQSimComponentConfigurator(config).configure(components);
        SwissDrtSetup.configureQSim(config, components);
        new SBBTransitEngineQSimModule().configure(components);
        assertTrue(components.hasComponent(DvrpModes.mode("drt")));
        assertTrue(components.hasNamedComponent("DynActivityEngine"));
        assertTrue(components.hasNamedComponent(SBBTransitEngineQSimModule.COMPONENT_NAME));
        assertFalse(components.hasNamedComponent("TransitEngine"));
    }

    private Config config() throws Exception {
        Files.writeString(temporary.getRoot().toPath().resolve("fleet.xml"), """
                <!DOCTYPE vehicles SYSTEM "http://matsim.org/files/dtd/dvrp_vehicles_v1.dtd">
                <vehicles>
                  <vehicle id="drt_0" start_link="1" t_0="3600" t_1="86400" capacity="4"/>
                </vehicles>
                """);
        var config = ConfigUtils.createConfig(new EqasimConfigGroup(), new DiscreteModeChoiceConfigGroup());
        config.setContext(temporary.getRoot().toURI().toURL());
        var dmc = DiscreteModeChoiceConfigGroup.getOrCreate(config);
        dmc.setModeAvailability(SwissModeChoiceModule.MODE_AVAILABILITY_NAME);
        dmc.setCachedModes(Set.of("car"));
        return config;
    }

    private static CommandLine command(String... args) throws Exception {
        return new CommandLine.Builder(args).allowOptions(SwissDrtSetup.VEHICLES_OPTION).build();
    }
}
