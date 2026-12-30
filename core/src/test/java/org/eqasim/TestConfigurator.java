package org.eqasim;

import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import org.eqasim.core.components.flow.FlowConfigGroup;
import org.eqasim.core.simulation.EqasimConfigurator;
import org.eqasim.core.simulation.analysis.EqasimAnalysisModule;
import org.eqasim.core.simulation.mode_choice.AbstractEqasimExtension;
import org.eqasim.core.simulation.mode_choice.parameters.ModeParameters;
import org.eqasim.core.simulation.vdf.VDFConfigGroup;
import org.matsim.api.core.v01.TransportMode;
import org.matsim.api.core.v01.population.Person;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;
import org.matsim.contribs.discrete_mode_choice.model.mode_availability.ModeAvailability;
import org.matsim.core.config.CommandLine;
import org.matsim.core.config.CommandLine.ConfigurationException;
import org.matsim.core.config.Config;

public class TestConfigurator extends EqasimConfigurator {
    public TestConfigurator() throws ConfigurationException {
        super(new CommandLine.Builder(new String[0]).build());
        registerAnalysis();
    }

    public TestConfigurator(CommandLine commandLine) {
        super(commandLine);
        registerAnalysis();

        registerModule(new AbstractEqasimExtension() {
            @Override
            public void installEqasimExtension() {
                bind(ModeParameters.class);
                bindModeAvailability("DefaultModeAvailability").to(TestModeAvailability.class);
            }
        });
    }

    // The core configurator does not register the analysis module. The tests need its outputs (trips, legs, PT legs,
    // travel times) and its main mode identifier, which knows the modes of the feeder and of the abstract access.
    private void registerAnalysis() {
        registerModule(new EqasimAnalysisModule());
    }

    // The VDF module takes two objects from the flow module, and a config needs the group of the flow module to install
    // it. GenerateConfig writes this group in every new config, but the stored configs of the tests are older.
    @Override
    public void updateConfig(Config config) {
        if (config.getModules().containsKey(VDFConfigGroup.GROUP_NAME)
                && !config.getModules().containsKey(FlowConfigGroup.GROUP_NAME)) {
            config.addModule(new FlowConfigGroup());
        }
        super.updateConfig(config);
    }

    public static class TestModeAvailability implements ModeAvailability {
        @Override
        public Collection<String> getAvailableModes(Person person, List<DiscreteModeChoiceTrip> trips) {
            Set<String> modes = new HashSet<>();
            modes.add(TransportMode.walk);
            modes.add(TransportMode.pt);
            modes.add(TransportMode.car);
            modes.add(TransportMode.bike);
            // Add special mode "car_passenger" if applicable
            Boolean isCarPassenger = (Boolean) person.getAttributes().getAttribute("isPassenger");
            if (isCarPassenger) {
                modes.add("car_passenger");
            }
            return modes;
        }
    }
}
