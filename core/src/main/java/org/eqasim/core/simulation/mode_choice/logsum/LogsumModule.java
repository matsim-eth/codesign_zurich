package org.eqasim.core.simulation.mode_choice.logsum;

import org.eqasim.core.components.config.EqasimConfigGroup;
import org.matsim.contribs.discrete_mode_choice.components.estimators.CumulativeTourEstimator;
import org.matsim.contribs.discrete_mode_choice.components.tour_finder.TourFinder;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceModel;
import org.matsim.contribs.discrete_mode_choice.model.constraints.CompositeTourConstraintFactory;
import org.matsim.contribs.discrete_mode_choice.model.mode_availability.ModeAvailability;
import org.matsim.contribs.discrete_mode_choice.model.mode_chain.ModeChainGeneratorFactory;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.EfficientTourBasedModel;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourBasedModel;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourConstraintFactory;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourEstimator;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourFilter;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilitySelectorFactory;
import org.matsim.contribs.discrete_mode_choice.modules.ModelModule;
import org.matsim.contribs.discrete_mode_choice.modules.SelectorModule;
import org.matsim.contribs.discrete_mode_choice.modules.config.DiscreteModeChoiceConfigGroup;
import org.matsim.contribs.discrete_mode_choice.modules.config.MultinomialLogitSelectorConfigGroup;
import org.matsim.core.config.groups.GlobalConfigGroup;
import org.matsim.core.controler.AbstractModule;
import org.matsim.core.utils.timing.TimeInterpretation;

import com.google.inject.Provides;

/** Writes the logsum of each person after the last iteration. */
public class LogsumModule extends AbstractModule {
	@Override
	public void install() {
		checkConfiguration();
		addControllerListenerBinding().to(LogsumWriter.class);
	}

	// The logsum is that of a multinomial logit over the alternatives of tours. Other settings give another quantity,
	// so the run stops before the simulation.
	private void checkConfiguration() {
		DiscreteModeChoiceConfigGroup dmcConfig = DiscreteModeChoiceConfigGroup.getOrCreate(getConfig());

		if (!SelectorModule.MULTINOMIAL_LOGIT.equals(dmcConfig.getSelector())) {
			throw new IllegalStateException(String.format(
					"eqasim.writeLogsums: DiscreteModeChoice.selector is '%s', but it must be '%s'",
					dmcConfig.getSelector(), SelectorModule.MULTINOMIAL_LOGIT));
		}

		ModelModule.ModelType modelType = dmcConfig.getModelType();

		if (modelType != ModelModule.ModelType.Tour && modelType != ModelModule.ModelType.EfficientTour) {
			throw new IllegalStateException(String.format(
					"eqasim.writeLogsums: DiscreteModeChoice.modelType is '%s', but it must be '%s' or '%s'", modelType,
					ModelModule.ModelType.Tour, ModelModule.ModelType.EfficientTour));
		}

		if (EqasimConfigGroup.get(getConfig()).getUsePseudoRandomErrors()) {
			throw new IllegalStateException(
					"eqasim.writeLogsums: eqasim.usePseudoRandomErrors is 'true', but it must be 'false'");
		}
	}

	// Not a singleton: each thread needs its own model, routers and caches
	@Provides
	LogsumEvaluator provideLogsumEvaluator(TourEstimator estimator, ModeAvailability modeAvailability,
			TourConstraintFactory constraintFactory, TourFinder tourFinder, TourFilter tourFilter,
			UtilitySelectorFactory selectorFactory, ModeChainGeneratorFactory modeChainGeneratorFactory,
			DiscreteModeChoiceConfigGroup dmcConfig, TimeInterpretation timeInterpretation,
			GlobalConfigGroup globalConfig) {
		MultinomialLogitSelectorConfigGroup selectorConfig = dmcConfig.getMultinomialLogitSelectorConfig();
		LogsumSelectorFactory logsumFactory = new LogsumSelectorFactory(selectorFactory,
				selectorConfig.getMaximumUtility(), selectorConfig.getMinimumUtility(),
				selectorConfig.getConsiderMinimumUtility());

		DiscreteModeChoiceModel model;

		if (dmcConfig.getModelType() == ModelModule.ModelType.EfficientTour) {
			model = new EfficientTourBasedModel((CumulativeTourEstimator) estimator, modeAvailability,
					(CompositeTourConstraintFactory) constraintFactory, tourFinder, tourFilter, logsumFactory,
					modeChainGeneratorFactory, dmcConfig.getFallbackBehaviour(), timeInterpretation);
		} else {
			model = new TourBasedModel(estimator, modeAvailability, constraintFactory, tourFinder, tourFilter,
					logsumFactory, modeChainGeneratorFactory, dmcConfig.getFallbackBehaviour(), timeInterpretation);
		}

		return new LogsumEvaluator(model, logsumFactory, globalConfig.getRandomSeed());
	}
}
