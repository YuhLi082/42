/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   monitor.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:12:59 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:12:59 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	check_burnout(t_sim *sim, long now)
{
	int		i;
	long	deadline;

	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		deadline = sim->coder[i].last_compile_start + sim->cfg.time_to_burnout;
		if (!sim->coder[i].done && now >= deadline)
		{
			sim->stop = 1;
			pthread_mutex_unlock(&sim->mutex);
			log_state(sim, sim->coder[i].id, "burned out");
			return (1);
		}
		i++;
	}
	return (0);
}

void	*monitor_routine(void *arg)
{
	t_sim	*sim;

	sim = (t_sim *)arg;
	while (1)
	{
		pthread_mutex_lock(&sim->mutex);
		if (sim->stop)
		{
			pthread_mutex_unlock(&sim->mutex);
			return (NULL);
		}
		if (check_burnout(sim, elapsed_ms(sim)))
			return (NULL);
		pthread_mutex_unlock(&sim->mutex);
		usleep(500);
	}
}
