/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   cleanup.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 00:58:48 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 00:58:48 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	init_coders(t_sim *sim)
{
	int	i;

	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		sim->coder[i].id = i + 1;
		sim->coder[i].sim = sim;
		sim->coder[i].last_compile_start = 0;
		sim->coder[i].compile_count = 0;
		sim->coder[i].done = 0;
		sim->coder[i].request = NULL;
		i++;
	}
}

static int	init_dongles(t_sim *sim)
{
	int	i;

	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		if (pthread_mutex_init(&sim->dongle[i].mutex, NULL) != 0)
			return (0);
		if (!heap_init(&sim->dongle[i].queue, sim->cfg.number_of_coders))
			return (0);
		sim->dongle[i].owner = NULL;
		sim->dongle[i].cooldown_until = 0;
		i++;
	}
	return (1);
}

int	init_sim(t_sim *sim, t_cfg cfg)
{
	memset(sim, 0, sizeof(*sim));
	sim->cfg = cfg;
	sim->coder = malloc(sizeof(t_coder) * cfg.number_of_coders);
	sim->dongle = malloc(sizeof(t_dongle) * cfg.number_of_coders);
	if (!sim->coder || !sim->dongle)
		return (0);
	init_coders(sim);
	if (!init_dongles(sim))
		return (0);
	if (pthread_mutex_init(&sim->mutex, NULL) != 0)
		return (0);
	if (pthread_mutex_init(&sim->log_mutex, NULL) != 0)
		return (0);
	if (pthread_cond_init(&sim->cond, NULL) != 0)
		return (0);
	sim->begin_time = now_ms();
	sim->stop = 0;
	sim->next_seq = 1;
	return (1);
}

void	destroy_sim(t_sim *sim)
{
	int	i;

	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		heap_destroy(&sim->dongle[i].queue);
		pthread_mutex_destroy(&sim->dongle[i].mutex);
		i++;
	}
	free(sim->coder);
	free(sim->dongle);
	pthread_mutex_destroy(&sim->mutex);
	pthread_mutex_destroy(&sim->log_mutex);
	pthread_cond_destroy(&sim->cond);
}
