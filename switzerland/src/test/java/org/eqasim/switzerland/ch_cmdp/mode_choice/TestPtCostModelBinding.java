package org.eqasim.switzerland.ch_cmdp.mode_choice;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.eqasim.core.simulation.mode_choice.cost.CostModel;
import org.eqasim.switzerland.ch_cmdp.mode_choice.costs.SwissPtIncentiveCostModel;
import org.junit.Test;
import org.matsim.core.config.CommandLine;
import org.matsim.core.config.Config;
import org.matsim.core.config.ConfigUtils;
import org.matsim.dsim.ExecutionContext;
import org.matsim.dsim.LocalContext;

import com.google.inject.Binding;
import com.google.inject.Guice;
import com.google.inject.Key;
import com.google.inject.multibindings.MapBinderBinding;
import com.google.inject.multibindings.MultibindingsTargetVisitor;
import com.google.inject.multibindings.MultibinderBinding;
import com.google.inject.multibindings.OptionalBinderBinding;
import com.google.inject.spi.DefaultBindingTargetVisitor;
import com.google.inject.spi.Dependency;
import com.google.inject.spi.Element;
import com.google.inject.spi.Elements;
import com.google.inject.spi.InjectionPoint;
import com.google.inject.spi.LinkedKeyBinding;

/**
 * The incentive of the municipality acts only if the cost model that a run names for PT is the one with the
 * incentive. This test reads the bindings of the module; it builds no simulation.
 */
public class TestPtCostModelBinding {
	private static class FindMapBinder extends DefaultBindingTargetVisitor<Object, MapBinderBinding<?>>
			implements MultibindingsTargetVisitor<Object, MapBinderBinding<?>> {
		@Override
		public MapBinderBinding<?> visit(MapBinderBinding<? extends Object> mapbinding) {
			return mapbinding;
		}

		@Override
		public MapBinderBinding<?> visit(MultibinderBinding<? extends Object> multibinding) {
			return null;
		}

		@Override
		public MapBinderBinding<?> visit(OptionalBinderBinding<? extends Object> optionalbinding) {
			return null;
		}
	}

	private static List<Element> elements() throws Exception {
		CommandLine commandLine = new CommandLine.Builder(new String[] {}).build();
		SwissModeChoiceModule module = new SwissModeChoiceModule(commandLine);

		// a module of MATSim takes the config from a first injector, as the controller does
		Config config = ConfigUtils.createConfig();
		Guice.createInjector(binder -> {
			binder.bind(Config.class).toInstance(config);
			binder.bind(ExecutionContext.class).toInstance(LocalContext.create(config));
		}).injectMembers(module);

		return Elements.getElements(module);
	}

	/** The cost models of the module: for each name, the class that is bound to it. */
	private static Map<String, Class<?>> costModels(List<Element> elements) {
		Map<String, Class<?>> models = new HashMap<>();

		for (Element element : elements) {
			if (element instanceof Binding<?> binding) {
				MapBinderBinding<?> mapBinder = binding.acceptTargetVisitor(new FindMapBinder());

				if (mapBinder != null && mapBinder.getValueTypeLiteral().getRawType() == CostModel.class) {
					for (Map.Entry<?, Binding<?>> entry : mapBinder.getEntries(elements)) {
						Key<?> target = ((LinkedKeyBinding<?>) entry.getValue()).getLinkedKey();
						models.put((String) entry.getKey(), target.getTypeLiteral().getRawType());
					}
				}
			}
		}

		return models;
	}

	@Test
	public void theCostModelThatARunNamesForPtSubtractsTheIncentive() throws Exception {
		Map<String, Class<?>> models = costModels(elements());

		assertNotNull(models.get(SwissModeChoiceModule.CAR_COST_MODEL_NAME));
		assertEquals(SwissPtIncentiveCostModel.class, models.get(SwissModeChoiceModule.PT_COST_MODEL_NAME));
	}

	/**
	 * MATSim injects only what a module binds ({@code requireExplicitBindings}). The class that a cost model name
	 * is linked to needs no binding of its own, but each object that its constructor takes does.
	 */
	@Test
	public void theModuleBindsWhatTheCostModelOfPtTakes() throws Exception {
		List<Element> elements = elements();
		Set<Key<?>> bound = new HashSet<>();

		for (Element element : elements) {
			if (element instanceof Binding<?> binding) {
				bound.add(binding.getKey());
			}
		}

		Class<?> model = costModels(elements).get(SwissModeChoiceModule.PT_COST_MODEL_NAME);

		for (Dependency<?> dependency : InjectionPoint.forConstructorOf(model).getDependencies()) {
			assertTrue("The module does not bind " + dependency.getKey(), bound.contains(dependency.getKey()));
		}
	}
}
