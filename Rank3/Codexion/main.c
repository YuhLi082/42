/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:19:10 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:19:10 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	start_threads(t_sim *sim)
{
	int	i;

	if (pthread_create(&sim->monitor, NULL, monitor_routine, sim) != 0)
		return (0);
	sim->monitor_started = 1;
	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		if (pthread_create(&sim->coder[i].thread, NULL,
				coder_routine, &sim->coder[i]) != 0)
			return (0);
		sim->coder_threads_started++;
		i++;
	}
	return (1);
}

static void	join_threads(t_sim *sim)
{
	int	i;

	i = 0;
	while (i < sim->coder_threads_started)
	{
		pthread_join(sim->coder[i].thread, NULL);
		i++;
	}
	if (sim->monitor_started)
		pthread_join(sim->monitor, NULL);
}

int	main(int argc, char **argv)
{
	t_cfg	cfg;
	t_sim	sim;

	if (!parse_args(argc, argv, &cfg))
	{
		fprintf(stderr, "Error: invalid arguments\n");
		return (1);
	}
	if (!init_sim(&sim, cfg))
	{
		fprintf(stderr, "Error: initialization failed\n");
		destroy_sim(&sim);
		return (1);
	}
	if (!start_threads(&sim))
	{
		fprintf(stderr, "Error: thread creation failed\n");
		pthread_mutex_lock(&sim.mutex);
		sim.stop = 1;
		pthread_cond_broadcast(&sim.cond);
		pthread_mutex_unlock(&sim.mutex);
	}
	join_threads(&sim);
	destroy_sim(&sim);
	return (0);
}
