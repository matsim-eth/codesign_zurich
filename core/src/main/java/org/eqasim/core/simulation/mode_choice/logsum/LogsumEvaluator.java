package org.eqasim.core.simulation.mode_choice.logsum;

import java.util.List;
import java.util.Random;

import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.Plan;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceModel;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;
import org.matsim.contribs.discrete_mode_choice.model.trip_based.candidates.TripCandidate;
import org.matsim.contribs.discrete_mode_choice.replanning.TripListConverter;
import org.matsim.core.population.PopulationUtils;
import org.matsim.utils.objectattributes.attributable.AttributesUtils;

/**
 * Computes the logsum of a person: the sum, over the tours of the selected plan, of ln sum exp(U) over the alternatives
 * of the tour. A tour that the model does not choose has one alternative, the modes of the plan.
 *
 * Not thread-safe.
 */
public class LogsumEvaluator {
	private final DiscreteModeChoiceModel model;
	private final LogsumSelectorFactory selectorFactory;
	private final long randomSeed;
	private final TripListConverter tripListConverter = new TripListConverter();

	/**
	 * @param model           a model that was built with the given selector factory
	 * @param selectorFactory the factory that collects the logsums
	 */
	public LogsumEvaluator(DiscreteModeChoiceModel model, LogsumSelectorFactory selectorFactory, long randomSeed) {
		this.model = model;
		this.selectorFactory = selectorFactory;
		this.randomSeed = randomSeed;
	}

	/** Returns NaN if a tour has no feasible alternative. The person and the plan are not changed. */
	public double evaluate(Person person) {
		try {
			Person copy = copy(person);
			List<DiscreteModeChoiceTrip> trips = tripListConverter.convert(copy.getSelectedPlan());

			if (trips.isEmpty()) {
				return 0.0;
			}

			selectorFactory.reset();
			List<TripCandidate> candidates;

			try {
				candidates = model.chooseModes(copy, trips, createRandom(person));
			} catch (DiscreteModeChoiceModel.NoFeasibleChoiceException e) {
				return Double.NaN;
			}

			if (selectorFactory.hasNoFeasibleAlternative()) {
				return Double.NaN;
			}

			double result = selectorFactory.getLogsum();

			for (int i = 0; i < trips.size(); i++) {
				if (!selectorFactory.isChosen(trips.get(i))) {
					result += candidates.get(i).getUtility();
				}
			}

			return result;
		} catch (Exception e) {
			throw new IllegalStateException("Cannot compute the logsum of person " + person.getId(), e);
		}
	}

	// A copy, because estimators may store values in the attributes of the person, which an output file writes
	private static Person copy(Person person) {
		Person copy = PopulationUtils.getFactory().createPerson(person.getId());
		AttributesUtils.copyAttributesFromTo(person, copy);

		Plan plan = PopulationUtils.createPlan(copy);
		PopulationUtils.copyFromTo(person.getSelectedPlan(), plan);

		copy.addPlan(plan);
		copy.setSelectedPlan(plan);

		return copy;
	}

	// One generator per person, so that the value does not depend on the order of the persons
	private Random createRandom(Person person) {
		return new Random(randomSeed * 0x9E3779B97F4A7C15L + person.getId().toString().hashCode());
	}
}
